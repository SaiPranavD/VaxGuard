from datetime import UTC, date, datetime
from typing import Literal

from pydantic import Field

from .auth import DB, APIRouter, U, audit, permit, require, rows, sql
from .registry import Record, form, policy
from .telemetry import now

router = APIRouter(prefix="/api/v1")


class Lot(Record):
    lot: str
    product: str
    manufacturer: str
    made: date
    expiry: date
    low: float = 2
    high: float = 8
    unit: str
    quantity: int = Field(gt=0)


class Adjustment(Record):
    slice: int
    delta: int
    reason: str
    reference: str


class Review(Record):
    slice: int
    decision: Literal["Quarantine", "Release", "Reject"]
    evidence: str


def today(c):
    return datetime.fromtimestamp(now(c), UTC).date()


def space(c, unit):
    reserved = sql(
        c,
        "SELECT coalesce(sum(qty),0) FROM shipments s JOIN stock r ON r.id=s.slice WHERE destination=? AND state!='Received'",
        unit,
    ).scalar()
    return (
        sql(
            c,
            "SELECT capacity-(SELECT coalesce(sum(qty),0) FROM stock WHERE unit=?) FROM units WHERE unit=?",
            unit,
            unit,
        ).scalar()
        - reserved
    )


def inventory(c, u):
    clause = "" if u["role"] == "SA" else " WHERE site=?"
    args = [] if not clause else [u["site"]]
    if u["role"] == "QC":
        clause += " AND id IN (SELECT slice FROM exposures)"
    if u["role"] == "CO":
        clause += " AND officer=?"
        args.append(u["login"])
    return rows(
        c,
        """SELECT id,lot,product,manufacturer,unit,site,qty,status,made,expiry,l.low,l.high,parent
        FROM stock JOIN units USING(unit) JOIN lots l USING(lot)"""
        + clause
        + " ORDER BY expiry,id",
        *args,
    )


def find(c, u, i):
    r = next((r for r in inventory(c, u) if r["id"] == i), None)
    require(r, 404)
    return r


@router.get("/inventory")
def view(c=DB, u=U):
    permit(u, "SA FM CO QC")
    forms = {
        "FM": [form("batches", Lot), form("adjustments", Adjustment)],
        "QC": [form("decisions", Review)],
    }
    items = inventory(c, u)
    p = policy(c)
    eligible = set()
    for x in items:
        days = (date.fromisoformat(x["expiry"]) - today(c)).days
        x["warnings"] = ", ".join(
            k
            for k, v in [
                ("Expired", days <= 0),
                ("Expiring", 0 < days <= p.expiry_days),
                ("Low", x["qty"] <= p.low_stock),
            ]
            if v
        )
        x["FEFO"] = ""
        if (
            days > 0
            and x["status"] == "Available"
            and x["qty"]
            and x["product"] not in eligible
        ):
            eligible.add(x["product"])
            x["FEFO"] = "First"
    ids = {x["id"] for x in items}
    return dict(
        forms=forms.get(u["role"], []),
        Stock=items,
        Movements=[
            r
            for r in rows(c, "SELECT * FROM movements ORDER BY id DESC")
            if r["slice"] in ids
        ],
        Exposures=[r for r in rows(c, "SELECT * FROM exposures") if r["slice"] in ids],
        Decisions=[r for r in rows(c, "SELECT * FROM decisions") if r["slice"] in ids],
    )


@router.post("/batches")
def add(body: Lot, c=DB, u=U):
    unit = rows(c, "SELECT * FROM units WHERE unit=? AND vehicle=0", body.unit)
    require(unit, 404)
    x = unit[0]
    permit(u, "FM", x["site"])
    require(
        body.made <= today(c) < body.expiry
        and body.low <= x["low"] < x["high"] <= body.high,
        422,
        "Incompatible dates or limits",
    )
    require(space(c, x["unit"]) >= body.quantity, 409, "Insufficient space")
    sql(
        c,
        "INSERT INTO lots VALUES(?,?,?,?,?,?,?)",
        body.lot,
        body.product,
        body.manufacturer,
        body.made.isoformat(),
        body.expiry.isoformat(),
        body.low,
        body.high,
    )
    i = sql(
        c,
        "INSERT INTO stock(lot,unit,qty,status,since) VALUES(?,?,?,'Available',?)",
        body.lot,
        body.unit,
        body.quantity,
        now(c),
    ).lastrowid
    sql(
        c,
        "INSERT INTO movements(slice,at,delta,actor,note) VALUES(?,?,?,?,?)",
        i,
        now(c),
        body.quantity,
        u["login"],
        "Received",
    )
    audit(c, u["login"], "receive", body.lot)
    return {"message": "Received stock", "slice": i}


@router.post("/adjustments")
def adjust(body: Adjustment, c=DB, u=U):
    permit(u, "FM")
    x = find(c, u, body.slice)
    require(
        not sql(
            c, "SELECT 1 FROM shipments WHERE slice=? AND state!='Received'", body.slice
        ).scalar(),
        409,
        "Reserved",
    )
    require(
        body.delta
        and -x["qty"] <= body.delta <= space(c, x["unit"])
        and x["status"] == "Available"
        and x["expiry"] > today(c).isoformat(),
        409,
        "Invalid adjustment",
    )
    sql(c, "UPDATE stock SET qty=qty+? WHERE id=?", body.delta, body.slice)
    sql(
        c,
        "INSERT INTO movements(slice,at,delta,actor,note,command) VALUES(?,?,?,?,?,?)",
        body.slice,
        now(c),
        body.delta,
        u["login"],
        body.reason,
        body.reference,
    )
    audit(c, u["login"], "adjust", body.reference)
    return {"message": "Reconciled"}


def expose(c, x, i, t):
    for r in rows(
        c,
        """WITH RECURSIVE affected(id) AS (
        SELECT id FROM stock WHERE unit=? AND since<=?
        UNION SELECT slice FROM history_windows WHERE unit=? AND started<=? AND ended>?
        UNION SELECT s.id FROM stock s JOIN affected a ON s.parent=a.id WHERE s.since>=?)
        SELECT * FROM stock WHERE id IN affected AND qty>0 AND status!='Reject'""",
        x["unit"],
        t,
        x["unit"],
        t,
        t,
        t,
    ):
        if sql(
            c, "INSERT OR IGNORE INTO exposures VALUES(?,?,?,'Hold')", r["id"], i, t
        ).rowcount:
            sql(c, "UPDATE stock SET status='Hold' WHERE id=?", r["id"])
            audit(c, "worker", "hold", str(r["id"]))


@router.post("/decisions")
def decide(body: Review, c=DB, u=U):
    permit(u, "QC")
    x = find(c, u, body.slice)
    require(x["status"] in ("Hold", "Quarantine"), 409, "No active hold")
    if body.decision != "Quarantine":
        require(x["status"] == "Quarantine", 409, "Confirm quarantine first")
    if body.decision == "Release":
        require(
            not sql(
                c,
                "SELECT 1 FROM watches w JOIN shipments s ON s.id=w.shipment WHERE s.slice=? AND (w.recovered IS NULL OR w.ack IS NULL)",
                body.slice,
            ).scalar(),
            409,
            "Shipment response or recovery pending",
        )
        require(
            not sql(
                c,
                "SELECT 1 FROM exposures JOIN incidents ON incident=id WHERE slice=? AND closed IS NULL",
                body.slice,
            ).scalar()
            and x["expiry"] > today(c).isoformat(),
            409,
            "Unresolved exposure or expired lot",
        )
    status = "Available" if body.decision == "Release" else body.decision
    sql(c, "UPDATE stock SET status=? WHERE id=?", status, body.slice)
    sql(c, "UPDATE exposures SET status=? WHERE slice=?", status, body.slice)
    sql(
        c,
        "INSERT INTO decisions VALUES(?,?,?,?,?)",
        body.slice,
        now(c),
        u["login"],
        body.decision,
        body.evidence,
    )
    audit(c, u["login"], body.decision, str(body.slice))
    return {"message": "Decision recorded"}
