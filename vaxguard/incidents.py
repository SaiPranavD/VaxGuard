from typing import Literal

from .auth import DB, APIRouter, U, audit, permit, require, rows, sql
from .registry import Record, form, policy
from .telemetry import now

router = APIRouter(prefix="/api/v1")


def staff(c, role, site):
    return (
        sql(
            c,
            "SELECT login FROM users WHERE role=? AND site=? AND active=1 ORDER BY login LIMIT 1",
            role,
            site,
        ).scalar()
        or sql(
            c, "SELECT login FROM users WHERE role='SA' AND active=1 LIMIT 1"
        ).scalar()
    )


def notify(c, i, to, t, message, p):
    sql(
        c,
        "INSERT INTO notices(incident,recipient,at,channel,body) VALUES(?,?,?,?,?)",
        i,
        to,
        t,
        p.delivery,
        message,
    )
    audit(c, "worker", "notify", str(i) + "/" + to)


def alert(c, x, reason, t, p, critical=False):
    opened = rows(
        c, "SELECT * FROM incidents WHERE unit=? AND closed IS NULL", x["unit"]
    )
    severity = "Critical" if critical else "Warning"
    to = sql(
        c,
        "SELECT login FROM users WHERE login=? AND site=? AND role='CO' AND active=1",
        x["officer"],
        x["site"],
    ).scalar() or staff(c, "SA", "network")
    if opened:
        r = opened[0]
        i = r["id"]
        if reason in r["reason"].split(", "):
            return i
        sql(
            c,
            "UPDATE incidents SET reason=reason||', '||?,review=0 WHERE id=?",
            reason,
            i,
        )
        if critical:
            sql(
                c,
                "UPDATE incidents SET severity='Critical',state='Open',deadline=CASE WHEN state IN ('Open','Escalated') THEN min(deadline,?) ELSE ? END,owner=? WHERE id=?",
                t + p.escalation_s,
                t + p.escalation_s,
                to,
                i,
            )
    else:
        i = sql(
            c,
            "INSERT INTO incidents(unit,reason,severity,state,owner,opened,deadline) VALUES(?,?,?,'Open',?,?,?)",
            x["unit"],
            reason,
            severity,
            to,
            t,
            t + p.escalation_s,
        ).lastrowid
    from .tracking import review

    review(c, x["unit"], i)
    if not sql(
        c,
        "SELECT 1 FROM shipments s JOIN stock z ON z.id=s.slice JOIN lots l USING(lot) WHERE vehicle=? AND state='Dispatched' AND l.low=? AND l.high=?",
        x["unit"],
        x["low"],
        x["high"],
    ).scalar() or reason not in (
        "Outside limit high",
        "Outside limit low",
        "Excursion high",
        "Excursion low",
        "Missing heartbeat",
    ):
        notify(c, i, to, t, reason, p)
    return i


def evaluate(c, r, rid):
    p = policy(c)
    x = rows(c, "SELECT * FROM units WHERE sensor=?", r.sensor_id)[0]
    last = rows(c, "SELECT * FROM risk WHERE sensor=?", r.sensor_id)
    t = r.observed_at
    side = int(r.temperature_c > x["high"]) - int(r.temperature_c < x["low"])
    if side or not r.power:
        sql(c, "UPDATE readings SET pinned=1 WHERE id=?", rid)
    if last and t < last[0]["last"]:
        if side:
            i = alert(c, x, "Late evidence", t, p, True)
            from .inventory import expose

            expose(c, x, i, t)
        return
    since = t
    if last and last[0]["side"] == side and t - last[0]["last"] < p.heartbeat_s:
        since = last[0]["since"]
    sql(
        c,
        "INSERT OR REPLACE INTO risk VALUES(?,?,?,?,?)",
        r.sensor_id,
        since,
        side,
        t,
        t,
    )
    if not r.power:
        alert(c, x, "Power failure", t, p, True)
    if r.door_open:
        alert(c, x, "Door open", t, p)
    if r.battery_pct < 15:
        alert(c, x, "Low battery", t, p)
    if side:
        sustained = t - since >= p.exposure_s
        incident = alert(
            c,
            x,
            ("Excursion" if sustained else "Outside limit")
            + (" high" if side > 0 else " low"),
            t,
            p,
            sustained,
        )
        from .inventory import expose

        expose(c, x, incident, t)
    from .analysis import update

    update(c, x, t, p)


def deadlines(c, t, p):
    for x in rows(c, "SELECT * FROM units"):
        sql(
            c,
            "INSERT OR IGNORE INTO risk(sensor,last,started) VALUES(?,?,?)",
            x["sensor"],
            t,
            t,
        )
        if (
            t - sql(c, "SELECT last FROM risk WHERE sensor=?", x["sensor"]).scalar()
            >= p.heartbeat_s
        ):
            alert(c, x, "Missing heartbeat", t, p, True)
    for r in rows(
        c,
        "SELECT i.*,site FROM incidents i JOIN units USING(unit) WHERE state IN ('Open','Escalated') AND deadline<=?",
        t,
    ):
        # Shipment watches own the five-minute deadline for cargo excursions.
        if (
            all(
                reason
                in {
                    "Outside limit high",
                    "Outside limit low",
                    "Excursion high",
                    "Excursion low",
                    "Missing heartbeat",
                }
                for reason in r["reason"].split(", ")
            )
            and sql(
                c,
                "SELECT 1 FROM watches w JOIN shipments s ON s.id=w.shipment WHERE s.vehicle=? AND w.opened>=?",
                r["unit"],
                r["opened"],
            ).scalar()
        ):
            continue
        owner = staff(c, "FM", r["site"])
        notify(
            c,
            r["id"],
            owner,
            t,
            "Escalation" if r["state"] == "Open" else "Reminder",
            p,
        )
        sql(
            c,
            "UPDATE incidents SET state='Escalated', owner=?,deadline=? WHERE id=?",
            owner,
            t + p.reminder_s,
            r["id"],
        )


class Action(Record):
    incident: int
    action: Literal[
        "Acknowledge", "Investigate", "Assign", "Repair", "Review", "Resolve"
    ]
    note: str
    technician: str = "none"


def scope(c, u):
    clause = {
        "SA": "1",
        "FM": "site=?",
        "CO": "officer=?",
        "MT": "tech=?",
        "QC": "site=?",
    }[u["role"]]
    args = (
        []
        if clause == "1"
        else [u["site"] if u["role"] in ("FM", "QC") else u["login"]]
    )
    if u["role"] in ("CO", "MT"):
        clause += " AND site=?"
        args.append(u["site"])
    return rows(
        c,
        "SELECT i.*,site,sensor,low,high FROM incidents i JOIN units USING(unit) WHERE "
        + clause
        + " ORDER BY id DESC",
        *args,
    )


@router.get("/incidents")
def incidents(c=DB, u=U):
    permit(u, "SA FM CO MT QC")
    items = scope(c, u)
    ids = {r["id"] for r in items}
    spec = form("actions", Action)
    spec["fields"]["action"]["enum"] = {
        "SA": ["Acknowledge"],
        "CO": ["Acknowledge", "Investigate"],
        "FM": ["Acknowledge", "Investigate", "Assign", "Resolve"],
        "MT": ["Repair"],
        "QC": ["Review"],
    }[u["role"]]
    return dict(
        forms=[spec],
        Inbox=[
            r
            for r in rows(
                c,
                "SELECT * FROM notices WHERE recipient=? ORDER BY id DESC LIMIT 50",
                u["login"],
            )
            if r["incident"] in ids
        ],
        Incidents=items,
        Timeline=[
            x
            for x in rows(c, "SELECT * FROM actions ORDER BY at DESC")
            if x["incident"] in ids
        ],
    )


@router.post("/actions")
def actions(body: Action, c=DB, u=U):
    permit(u, "SA FM CO MT QC")
    i = body.incident
    r = next((r for r in scope(c, u) if r["id"] == i), None)
    require(r and not r["closed"], 404)
    a = body.action
    t = now(c)
    if a == "Acknowledge":
        require(r["owner"] == u["login"] and r["state"] in ("Open", "Escalated"))
        sql(c, "UPDATE incidents SET state='Acknowledged' WHERE id=?", i)
    elif a == "Investigate":
        permit(u, "CO FM")
        require(r["state"] == "Acknowledged", 409)
        sql(c, "UPDATE incidents SET state='InProgress' WHERE id=?", i)
    else:
        require(r["state"] == "InProgress", 409, "Investigate first")
        if a == "Assign":
            permit(u, "FM")
            require(
                sql(
                    c,
                    "SELECT login FROM users WHERE active AND login=? AND role='MT' AND site=?",
                    body.technician,
                    r["site"],
                ).scalar()
            )
            sql(c, "UPDATE incidents SET tech=? WHERE id=?", body.technician, i)
        elif a == "Repair":
            permit(u, "MT")
        elif a == "Review":
            permit(u, "QC")
            sql(c, "UPDATE incidents SET review=1 WHERE id=?", i)
        else:
            permit(u, "FM")
            last = rows(
                c,
                "SELECT * FROM readings WHERE sensor=? ORDER BY at DESC,id DESC LIMIT 1",
                r["sensor"],
            )
            require(
                r["review"]
                and last
                and last[0]["power"]
                and not last[0]["door"]
                and last[0]["battery"] >= 15
                and r["low"] <= last[0]["temp"] <= r["high"]
                and t - last[0]["at"] < policy(c).heartbeat_s,
                409,
                "Needs review and recovery",
            )
            sql(c, "UPDATE incidents SET state='Resolved',closed=? WHERE id=?", t, i)
    sql(c, "INSERT INTO actions VALUES(?,?,?,?,?)", i, t, u["login"], a, body.note)
    audit(c, u["login"], a, str(i))
    return {"message": "Recorded " + a}
