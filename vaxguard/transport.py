from math import asin, cos, radians, sin, sqrt
from typing import Literal

from pydantic import Field

from .auth import DB, APIRouter, U, audit, permit, require, rows, sql
from .inventory import find, inventory, space, today
from .registry import Record, form, policy
from .telemetry import now

router = APIRouter(prefix="/api/v1")


class Plan(Record):
    slice: int
    quantity: int = Field(gt=0)
    destination: str
    vehicle: str
    carrier: str


class Event(Record):
    shipment: int
    event: Literal["Approve", "Co-sign", "Dispatch", "Receive"]


def distance(a, b):
    lat, lon, lat2, lon2 = map(radians, [a["lat"], a["lon"], b["lat"], b["lon"]])
    return round(
        12742
        * asin(
            sqrt(
                min(
                    1,
                    sin((lat2 - lat) / 2) ** 2
                    + cos(lat) * cos(lat2) * sin((lon2 - lon) / 2) ** 2,
                )
            )
        ),
        1,
    )


def healthy(c, x):
    last = rows(
        c,
        "SELECT * FROM readings WHERE sensor=? ORDER BY at DESC,id DESC LIMIT 1",
        x["sensor"],
    )
    return (
        last
        and last[0]["power"]
        and x["low"] <= last[0]["temp"] <= x["high"]
        and now(c) - last[0]["at"] < policy(c).heartbeat_s
        and not sql(
            c, "SELECT 1 FROM incidents WHERE unit=? AND closed IS NULL", x["unit"]
        ).scalar()
    )


def options(c, r):
    source = rows(c, "SELECT * FROM sites WHERE site=?", r["site"])[0]
    result = []
    for x in rows(
        c,
        "SELECT * FROM units JOIN sites USING(site) WHERE vehicle=0 AND site!=? AND low>=? AND high<=?",
        r["site"],
        r["low"],
        r["high"],
    ):
        free = space(c, x["unit"])
        if free > 0 and healthy(c, x):
            km = distance(source, x)
            result.append(
                dict(
                    slice=r["id"],
                    destination=x["unit"],
                    site=x["site"],
                    available=free,
                    estimated_km=km,
                    estimated_minutes=round(km * 1.5),
                    hours=x["hours"],
                    reason="Fresh, powered, compatible",
                )
            )
    return sorted(
        result, key=lambda x: (x["estimated_km"], -x["available"], x["destination"])
    )


def visible(c, u):
    items = rows(
        c,
        """SELECT s.*,(SELECT code FROM shipment_codes WHERE shipment=s.id) AS tracking_code,a.site AS sender,b.site AS receiver,r.qty,r.lot,r.status,l.low,l.high,(SELECT temp FROM journey_samples j JOIN readings v ON j.reading=v.id WHERE j.shipment=s.id ORDER BY v.at DESC,v.id DESC LIMIT 1) AS temperature
        FROM shipments s JOIN units a ON a.unit=s.origin JOIN units b ON b.unit=s.destination
        JOIN stock r ON s.slice=r.id JOIN lots l ON l.lot=r.lot ORDER BY s.id DESC""",
    )
    if u["role"] == "SA":
        return items
    if u["role"] == "TO":
        return [
            x for x in items if x["carrier"] == u["login"] and x["sender"] == u["site"]
        ]
    return [
        x
        for x in items
        if u["site"] in (x["sender"], x["receiver"])
        and (u["role"] != "QC" or x["status"] != "Available")
    ]


@router.get("/transport")
def transport(c=DB, u=U):
    permit(u, "SA FM CO QC TO")
    plans = u["role"] in ("FM", "CO")
    forms = [form("shipments", Plan)] if plans else []
    if u["role"] in ("FM", "TO", "QC"):
        spec = form("custody", Event)
        spec["fields"]["event"]["enum"] = {
            "TO": ["Dispatch"],
            "FM": ["Approve", "Receive"],
            "QC": ["Co-sign"],
        }[u["role"]]
        forms.append(spec)
    trips = visible(c, u)
    ids = {r["id"] for r in trips}
    routes = (
        [
            o
            for r in inventory(c, u)
            if r["qty"] and r["status"] != "Reject"
            for o in options(c, r)
        ]
        if plans
        else []
    )
    telemetry = []
    for trip in trips:
        if trip["state"] == "Dispatched":
            telemetry.extend(
                rows(
                    c,
                    "SELECT unit,at,temp,power,source FROM readings JOIN units USING(sensor) WHERE unit=? AND at>=? ORDER BY at DESC LIMIT 10",
                    trip["vehicle"],
                    trip["created"],
                )
            )
    return dict(
        forms=forms,
        Transit=telemetry,
        Recommendations=routes,
        Manifests=trips,
        Custody=[r for r in rows(c, "SELECT * FROM custody") if r["shipment"] in ids],
    )


@router.post("/shipments")
def plan(body: Plan, c=DB, u=U):
    return reserve(body, c, u)


def reserve(body: Plan, c, u):
    permit(u, "CO FM")
    x = find(c, u, body.slice)
    require(
        x["qty"] >= body.quantity
        and x["status"] != "Reject"
        and x["expiry"] > today(c).isoformat(),
        409,
    )
    require(
        not sql(
            c, "SELECT 1 FROM shipments WHERE slice=? AND state!='Received'", body.slice
        ).scalar(),
        409,
    )
    require(
        any(
            r["destination"] == body.destination and r["available"] >= body.quantity
            for r in options(c, x)
        ),
        409,
        "No compatible storage",
    )
    vehicle = rows(
        c,
        "SELECT * FROM units WHERE unit=? AND vehicle=1 AND site=? AND capacity>=? AND low>=? AND high<=?",
        body.vehicle,
        x["site"],
        body.quantity,
        x["low"],
        x["high"],
    )
    require(
        vehicle
        and healthy(c, vehicle[0])
        and sql(
            c,
            "SELECT 1 FROM users WHERE role='TO' AND site=? AND active AND login=?",
            x["site"],
            body.carrier,
        ).scalar(),
        409,
        "Check vehicle and officer",
    )
    supervisor = sql(
        c,
        "SELECT login FROM users WHERE role='FM' AND site=? AND active=1 ORDER BY login LIMIT 1",
        x["site"],
    ).scalar()
    caretaker = vehicle[0]["officer"]
    require(
        supervisor
        and sql(
            c,
            "SELECT 1 FROM users WHERE login=? AND active=1 AND role='CO' AND site=?",
            caretaker,
            x["site"],
        ).scalar(),
        409,
        "Assign a caretaker and supervisor",
    )
    i = body.slice
    if x["qty"] > body.quantity:
        sql(c, "UPDATE stock SET qty=qty-? WHERE id=?", body.quantity, i)
        i = sql(
            c,
            "INSERT INTO stock(lot,unit,qty,status,since,parent) VALUES(?,?,?,?,?,?)",
            x["lot"],
            x["unit"],
            body.quantity,
            x["status"],
            now(c),
            i,
        ).lastrowid
        sql(
            c,
            "INSERT INTO exposures SELECT ?,incident,at,status FROM exposures WHERE slice=?",
            i,
            body.slice,
        )
        for target, qty in [(i, body.quantity), (body.slice, -body.quantity)]:
            sql(
                c,
                "INSERT INTO movements(slice,at,delta,actor,note) VALUES(?,?,?,?,?)",
                target,
                now(c),
                qty,
                u["login"],
                "Split",
            )
    trip = sql(
        c,
        "INSERT INTO shipments(slice,origin,destination,vehicle,carrier,state,created) VALUES(?,?,?,?,?,'Planned',?)",
        i,
        x["unit"],
        body.destination,
        body.vehicle,
        body.carrier,
        now(c),
    ).lastrowid
    from .tracking import assign_code

    sql(
        c,
        "UPDATE shipments SET caretaker=?,supervisor=? WHERE id=?",
        caretaker,
        supervisor,
        trip,
    )
    assign_code(c, trip)
    audit(c, u["login"], "plan", str(trip))
    return {"message": "Reserved shipment " + str(trip), "shipment": trip}


@router.post("/custody")
def transition(body: Event, c=DB, u=U):
    permit(u, "FM QC TO")
    i = body.shipment
    x = next((r for r in visible(c, u) if r["id"] == i), None)
    require(x, 404)
    a = body.event
    require(
        x["state"] == ("Dispatched" if a == "Receive" else "Planned"),
        409,
        "Invalid custody state",
    )
    if a in ("Approve", "Co-sign"):
        permit(u, "FM" if a == "Approve" else "QC", x["sender"])
        col = "approved" if a == "Approve" else "cosigned"
        sql(c, "UPDATE shipments SET " + col + "=? WHERE id=?", u["login"], i)
    else:
        if a == "Dispatch":
            permit(u, "TO")
            require(
                x["approved"]
                and (x["status"] == "Available" or x["cosigned"])
                and x["status"] != "Reject",
                409,
                "Missing approval or rejected",
            )
            require(
                sql(c, "SELECT expiry FROM lots WHERE lot=?", x["lot"]).scalar()
                > today(c).isoformat(),
                409,
            )
            unit, state = x["vehicle"], "Dispatched"
        else:
            permit(u, "FM", x["receiver"])
            unit, state = x["destination"], "Received"
        for target in {unit, x["destination"]}:
            require(
                healthy(c, rows(c, "SELECT * FROM units WHERE unit=?", target)[0]),
                409,
                "Unsafe or stale destination",
            )
        sql(
            c,
            "INSERT INTO history_windows SELECT id,unit,since,? FROM stock WHERE id=?",
            now(c),
            x["slice"],
        )
        sql(c, "UPDATE stock SET unit=?,since=? WHERE id=?", unit, now(c), x["slice"])
        sql(c, "UPDATE shipments SET state=? WHERE id=?", state, i)
    sql(c, "INSERT INTO custody VALUES(?,?,?,?)", i, now(c), u["login"], a)
    if a in ("Dispatch", "Receive"):
        from .tracking import milestone

        milestone(c, i, state, a)
    audit(c, u["login"], a, str(i))
    return {"message": a + " recorded"}


@router.get("/journey/{code}")
def journey(code: str, c=DB, u=U):
    permit(u, "SA FM CO TO QC")
    r = next((v for v in visible(c, u) if v["tracking_code"] == code), None)
    require(r, 404)
    r.update(
        rows(
            c,
            "SELECT product,manufacturer,expiry,l.low,l.high,sensor FROM lots l JOIN units ON unit=? WHERE lot=?",
            r["vehicle"],
            r["lot"],
        )[0]
    )
    r["samples"] = rows(
        c,
        "SELECT at,temp,power,source FROM journey_samples JOIN readings ON readings.id=reading WHERE shipment=? ORDER BY at,id",
        r["id"],
    )
    r["forecast"] = (
        rows(c, "SELECT * FROM predictions WHERE sensor=?", r["sensor"])
        if r["state"] == "Dispatched"
        else []
    )
    r["events"] = rows(
        c, "SELECT * FROM custody WHERE shipment=? ORDER BY rowid", r["id"]
    )
    r["clock"] = now(c)
    r["stale"] = r["state"] == "Dispatched" and (
        not r["samples"] or now(c) - r["samples"][-1]["at"] >= policy(c).heartbeat_s
    )
    return r
