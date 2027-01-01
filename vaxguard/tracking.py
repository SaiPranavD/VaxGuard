import secrets

from fastapi import Request, Response

from .auth import DB, APIRouter, audit, require, rows, sql
from .commerce import C, digest, event, one, stamp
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
        r["org"] == u["org"] and r["state"] == "Allocated", 404, "Shipment unavailable"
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
        shares=rows(
            c,
            "SELECT id,expires FROM shares WHERE ref=? AND revoked=0 AND expires>?",
            ref,
            stamp(),
        ),
    )


@router.post("/customer/shipments/{ref}/shares")
def share(ref: str, c=DB, u=C):
    owner(c, ref, u)
    token = secrets.token_urlsafe(24)
    i = sql(
        c,
        "INSERT INTO shares(ref,token,expires) VALUES(?,?,?)",
        ref,
        digest(token),
        stamp() + 86400,
    ).lastrowid
    audit(c, "customer:" + u["login"], "share", ref)
    return dict(code=token, id=i)


@router.delete("/customer/shipments/{ref}/shares/{i}")
def revoke(ref: str, i: int, c=DB, u=C):
    owner(c, ref, u)
    require(
        sql(c, "UPDATE shares SET revoked=1 WHERE ref=? AND id=?", ref, i).rowcount, 404
    )
    audit(c, "customer:" + u["login"], "revoke share", ref)
    return {"message": "Revoked"}


class Lookup(Record):
    code: str


@router.post("/public/track")
def track(body: Lookup, request: Request, response: Response, c=DB):
    response.headers["Cache-Control"] = "no-store"
    ip = request.client.host
    sql(c, "DELETE FROM tracking_attempts WHERE at<?", stamp() - 60)
    require(
        sql(c, "SELECT count(*) FROM tracking_attempts WHERE ip=?", ip).scalar() < 30,
        429,
        "Retry later",
    )
    sql(c, "INSERT INTO tracking_attempts VALUES(?,?)", ip, stamp())
    found = rows(
        c,
        """SELECT phase,at FROM milestones JOIN shares USING(ref)
        WHERE token=? AND revoked=0 AND expires>? ORDER BY milestones.id DESC LIMIT 1""",
        digest(body.code),
        stamp(),
    )
    return (
        found[0] | {"simulation": request.app.state.demo}
        if found
        else {"detail": "Tracking information unavailable"}
    )
