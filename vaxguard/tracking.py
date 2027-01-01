import secrets

from fastapi import Request, Response

from .auth import DB, APIRouter, require, rows, sql
from .commerce import C, event, one, stamp
from .registry import Record, policy
from .telemetry import now

router = APIRouter(prefix="/api/v1")


def milestone(c, shipment, phase, source):
    ref = sql(c, "SELECT ref FROM booking_links WHERE shipment=?", shipment).scalar()
    if (
        ref
        and sql(
            c,
            "INSERT OR IGNORE INTO milestones(ref,phase,at,source) VALUES(?,?,?,?)",
            ref,
            phase,
            now(c),
            str(shipment) + ":" + source,
        ).rowcount
    ):
        event(c, ref, phase, "transport")


def capture(c, reading, rid):
    active = rows(
        c,
        """SELECT l.ref,s.id FROM booking_links l JOIN shipments s ON s.id=l.shipment
        JOIN units u ON u.unit=s.vehicle JOIN custody d ON d.shipment=s.id AND d.event='Dispatch'
        WHERE u.sensor=? AND s.state='Dispatched' AND d.at<=?""",
        reading.sensor_id,
        reading.observed_at,
    )
    for r in active:
        sql(c, "INSERT INTO evidence VALUES(?,?)", r["ref"], rid)
        sql(c, "UPDATE readings SET pinned=1 WHERE id=?", rid)


def review(c, unit, incident):
    shipment = sql(
        c, "SELECT id FROM shipments WHERE vehicle=? AND state='Dispatched'", unit
    ).scalar()
    if shipment:
        milestone(
            c, shipment, "Handling review in progress", "incident-" + str(incident)
        )


def owner(c, ref, u):
    r = one(c, ref)
    require(
        r["org"] == u["org"]
        and r["state"] == "Allocated"
        and sql(c, "SELECT owner FROM booking_links WHERE ref=?", ref).scalar()
        == u["login"],
        404,
        "Shipment unavailable",
    )
    return r


@router.get("/customer/shipments/{ref}")
def shipment(ref: str, c=DB, u=C):
    owner(c, ref, u)
    history = rows(
        c,
        """SELECT at,temp,source FROM evidence e JOIN readings r ON r.id=e.reading
        WHERE e.ref=? ORDER BY at DESC,r.id DESC LIMIT 500""",
        ref,
    )[::-1]
    profile = rows(
        c,
        """SELECT s.state,l.low,l.high FROM booking_links b JOIN shipments s ON b.shipment=s.id
        JOIN stock x ON x.id=s.slice JOIN lots l USING(lot) WHERE b.ref=?""",
        ref,
    )[0]
    p = policy(c)
    for old, new in zip(history, history[1:]):
        new["gap"] = new["at"] - old["at"] >= p.heartbeat_s
    stale = profile["state"] == "Dispatched" and (
        not history or now(c) - history[-1]["at"] >= p.heartbeat_s
    )
    return dict(
        profile=profile,
        history=history,
        stale=stale,
        milestones=rows(
            c, "SELECT phase,at FROM milestones WHERE ref=? ORDER BY id", ref
        ),
        code=sql(
            c,
            "SELECT code FROM shipment_codes JOIN booking_links USING(shipment) WHERE ref=?",
            ref,
        ).scalar(),
    )


def assign_code(c, shipment):
    for _ in range(100):
        code = str(100000 + secrets.randbelow(900000))
        if sql(
            c,
            "INSERT INTO shipment_codes VALUES(?,?) ON CONFLICT(code) DO NOTHING",
            shipment,
            code,
        ).rowcount:
            return
    require(False, 503, "Tracking numbers unavailable")


@router.delete("/customer/shipments/{ref}/otp/{i}")
def reject(ref: str, i: int, c=DB, u=C):
    owner(c, ref, u)
    sql(c, "DELETE FROM tracking_challenges WHERE ref=? AND rowid=?", ref, i)
    return {"message": "OTP dismissed"}


class Lookup(Record):
    code: str
    challenge: str | None = None
    otp: str | None = None


@router.post("/public/track")
def track(body: Lookup, request: Request, response: Response, c=DB):
    response.headers["Cache-Control"] = "no-store"
    ip = request.client.host
    t = stamp()
    sql(c, "DELETE FROM tracking_attempts WHERE at<?", t - 60)
    require(
        sql(c, "SELECT count(*) FROM tracking_attempts WHERE ip=?", ip).scalar() < 30,
        429,
        "Retry later",
    )
    sql(c, "INSERT INTO tracking_attempts VALUES(?,?)", ip, t)
    sql(c, "DELETE FROM tracking_challenges WHERE expires<=?", t)
    ref = sql(
        c,
        """SELECT b.ref FROM shipment_codes s JOIN booking_links b USING(shipment)
        JOIN requests r USING(ref) JOIN customers u ON u.login=b.owner AND u.org=r.org
        WHERE s.code=? AND u.active=1 AND r.state='Allocated'""",
        body.code,
    ).scalar()
    if body.challenge is None and body.otp is None:
        # Respond identically for unknown numbers. Only the original booker sees the OTP.
        challenge = secrets.token_hex(16)
        if (
            ref
            and sql(
                c, "SELECT count(*) FROM tracking_challenges WHERE ref=?", ref
            ).scalar()
            < 3
        ):
            sql(
                c,
                "INSERT INTO tracking_challenges(challenge,ref,otp,expires) VALUES(?,?,?,?)",
                challenge,
                ref,
                str(1000 + secrets.randbelow(9000)),
                t + 300,
            )
        return {"challenge": challenge}
    item = rows(
        c,
        "SELECT otp,tries FROM tracking_challenges WHERE ref=? AND challenge=?",
        ref,
        body.challenge,
    )
    if item:
        valid = secrets.compare_digest(
            item[0]["otp"].encode(), (body.otp or "").encode()
        )
        if valid or item[0]["tries"] >= 2:
            sql(c, "DELETE FROM tracking_challenges WHERE challenge=?", body.challenge)
        else:
            sql(
                c,
                "UPDATE tracking_challenges SET tries=tries+1 WHERE challenge=?",
                body.challenge,
            )
        if valid:
            latest = rows(
                c,
                "SELECT phase,at FROM milestones WHERE ref=? ORDER BY id DESC LIMIT 1",
                ref,
            )
            if latest:
                return latest[0] | {"simulation": request.app.state.demo}
    return {
        "detail": "Invalid or expired OTP. Check the shipment number and request ID."
    }
