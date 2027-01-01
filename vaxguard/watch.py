from .auth import DB, U, sql, rows, require, audit
from .registry import Record
from .telemetry import now
from .transport import router, visible


def record(c, i, t, who, msg, delivery=None):
    sql(
        c,
        "INSERT INTO journal(watch,at,actor,action,delivery) VALUES(?,?,?,?,?)",
        i,
        t,
        who,
        msg,
        delivery,
    )
    audit(c, who, "shipment response", str(i))


def check(c, s, kind, bad, t, temp):
    i = sql(
        c,
        "SELECT id FROM watches WHERE shipment=? AND kind=? AND recovered IS NULL",
        s["id"],
        kind,
    ).scalar()
    if bad and not i:
        i = sql(
            c,
            "INSERT INTO watches(shipment,kind,opened,due,temp) VALUES(?,?,?,?,?)",
            s["id"],
            kind,
            t,
            t + 300,
            temp,
        ).lastrowid
        for who in [s["carrier"], s["caretaker"]]:
            record(c, i, t, who, kind, "In-app")
    elif i and not bad:
        sql(c, "UPDATE watches SET recovered=? WHERE id=?", t, i)
        record(c, i, t, "worker", "Recovered · quality review required")
    elif i and bad:
        sql(c, "UPDATE watches SET temp=? WHERE id=?", temp, i)


def sample(c, r):
    t = r.observed_at
    for s in rows(
        c,
        """SELECT s.id,s.carrier,s.caretaker,l.low,l.high FROM shipments s JOIN units u ON s.vehicle=u.unit JOIN stock x ON s.slice=x.id JOIN lots l USING(lot) JOIN custody d ON d.shipment=s.id WHERE s.state='Dispatched' AND u.sensor=? AND d.event='Dispatch' AND d.at<=?""",
        r.sensor_id,
        t,
    ):
        if sql(
            c, "SELECT 1 FROM readings WHERE sensor=? AND at>?", r.sensor_id, t
        ).scalar():
            continue
        check(c, s, "Monitoring failure", False, t, r.temperature_c)
        check(
            c,
            s,
            "Temperature excursion",
            not s["low"] <= r.temperature_c <= s["high"],
            t,
            r.temperature_c,
        )


def escalate(c, t):
    for w in rows(
        c,
        """SELECT w.*,s.supervisor FROM watches w JOIN shipments s ON s.id=w.shipment WHERE due<=? AND escalated IS NULL AND (recovered IS NULL OR ack IS NULL OR recovered>due OR ack>due)""",
        t,
    ):
        sql(c, "UPDATE watches SET escalated=? WHERE id=?", t, w["id"])
        record(c, w["id"], t, w["supervisor"], "Escalated · " + w["kind"], "In-app")


def deadlines(c, t, p):
    for s in rows(
        c,
        """SELECT s.*,u.sensor FROM shipments s JOIN units u ON s.vehicle=u.unit WHERE s.state='Dispatched'""",
    ):
        last = sql(
            c, "SELECT max(at) FROM readings WHERE sensor=?", s["sensor"]
        ).scalar()
        if last is None or t - last >= p.heartbeat_s:
            check(c, s, "Monitoring failure", True, t, None)
    # After receipt, only a new measurement from the receiving unit can establish recovery.
    for w in rows(
        c,
        """SELECT s.id,w.kind,l.low,l.high,r.temp,r.at,r.power FROM watches w JOIN shipments s ON s.id=w.shipment JOIN stock x ON x.id=s.slice JOIN lots l USING(lot) JOIN units u ON u.unit=x.unit JOIN custody d ON d.shipment=s.id AND d.event='Receive' JOIN readings r ON r.id=(SELECT id FROM readings WHERE sensor=u.sensor ORDER BY at DESC,id DESC LIMIT 1) WHERE w.recovered IS NULL AND s.state='Received' AND r.at>d.at""",
    ):
        if (
            t - w["at"] < p.heartbeat_s
            and w["power"]
            and w["low"] <= w["temp"] <= w["high"]
        ):
            check(c, w, w["kind"], False, w["at"], w["temp"])
    escalate(c, t)


class Reply(Record):
    note: str
    acknowledge: bool = False


def respond(c, i, login, b):
    r = rows(
        c,
        "SELECT w.ack,s.carrier,s.caretaker,s.supervisor FROM watches w JOIN shipments s ON s.id=w.shipment WHERE w.id=?",
        i,
    )
    require(
        r and login in [r[0][k] for k in ("carrier", "caretaker", "supervisor")], 403
    )
    t = now(c)
    if b.acknowledge:
        require(login in (r[0]["carrier"], r[0]["caretaker"]), 403)
        if not sql(
            c, "UPDATE watches SET ack=? WHERE id=? AND ack IS NULL", t, i
        ).rowcount:
            return
    record(
        c, i, t, login, ("Acknowledged · " if b.acknowledge else "Action · ") + b.note
    )


@router.post("/watches/{i}")
def reply(i: int, body: Reply, c=DB, u=U):
    require(
        any(
            s["id"] == sql(c, "SELECT shipment FROM watches WHERE id=?", i).scalar()
            for s in visible(c, u)
        ),
        403,
    )
    respond(c, i, u["login"], body)
    return {"message": "Recorded"}


@router.get("/watches")
def feed(c=DB, u=U):
    require(u["role"] in ("FM", "SA", "TO", "CO", "QC"))
    scope = {s["id"]: s for s in visible(c, u)}
    result = []
    for w in rows(c, "SELECT * FROM watches ORDER BY id DESC"):
        if w["shipment"] not in scope:
            continue
        s = scope[w["shipment"]]
        w.update(
            code=s["tracking_code"],
            vehicle=s["vehicle"],
            events=rows(c, "SELECT * FROM journal WHERE watch=? ORDER BY id", w["id"]),
            canAck=u["login"] in [s["carrier"], s["caretaker"]],
            canAct=u["login"] in [s["carrier"], s["caretaker"], s["supervisor"]],
        )
        w.update(rows(c, "SELECT low,high FROM lots WHERE lot=?", s["lot"])[0])
        result.append(w)
    return dict(clock=now(c), items=result)
