import json
import secrets
import time
from datetime import datetime
from typing import Literal

from fastapi import Request
from pydantic import Field

from .auth import DB, APIRouter, U, audit, permit, require, rows, sql
from .customers import C, account, digest
from .registry import Record

router = APIRouter(prefix="/api/v1")


def stamp():
    return int(time.time())


def throttle(c, request):
    ip = request.client.host
    sql(c, "DELETE FROM intake WHERE at<?", stamp() - 60)
    require(
        sql(c, "SELECT count(*) FROM intake WHERE ip=?", ip).scalar() < 30,
        429,
        "Try again later",
    )
    sql(c, "INSERT INTO intake VALUES(?,?)", ip, stamp())


class Journey(Record):
    destination: str
    service: Literal[
        "Healthcare logistics",
        "Cold chain solutions",
        "Transport and storage",
        "Temperature monitoring",
    ]
    packages: int = Field(gt=0, le=10000)
    units: int = Field(gt=0, le=1000000)
    product: str
    low: float
    high: float
    pickup: datetime
    until: datetime


class Intake(Record):
    key: str = Field(min_length=12)
    company: str
    contact: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    site: str
    journey: Journey | None = None
    topic: str | None = None
    description: str | None = Field(None, max_length=500)
    related: str | None = None


def validate(c, b):
    require(
        sql(c, "SELECT 1 FROM sites WHERE site=?", b.site).scalar(),
        422,
        "Unknown origin",
    )
    j = b.journey
    if j:
        require(
            j.destination != b.site
            and sql(c, "SELECT 1 FROM sites WHERE site=?", j.destination).scalar(),
            422,
            "Select a different registered destination",
        )
        require(
            -150 <= j.low < j.high <= 100
            and j.pickup.tzinfo
            and j.until.tzinfo
            and stamp() < j.pickup.timestamp() < j.until.timestamp(),
            422,
            "Check limits and future pickup window",
        )


def one(c, ref):
    found = rows(c, "SELECT * FROM requests WHERE ref=?", ref)
    require(found, 404, "Request unavailable")
    return found[0]


def event(c, ref, body, actor):
    r = one(c, ref)
    sql(c, "UPDATE requests SET version=version+1 WHERE ref=?", ref)
    if r["kind"] == "Booking":
        sql(
            c,
            """INSERT INTO inbox(ref,recipient,body,at)
            SELECT ?,login,?,? FROM customers WHERE org=? AND active=1 AND login=(
            SELECT substr(actor,10) FROM commands WHERE result=? AND actor LIKE 'customer:%')""",
            ref,
            body,
            stamp(),
            r["org"],
            ref,
        )
    elif r["org"]:
        sql(
            c,
            "INSERT INTO inbox(ref,recipient,body,at) SELECT ?,login,?,? FROM customers WHERE org=? AND active=1",
            ref,
            body,
            stamp(),
            r["org"],
        )
    audit(c, actor, body, ref)


def create(c, b, member, kind):
    validate(c, b)
    actor = "customer:" + member["login"] if member else "guest"
    check = digest(kind + b.model_dump_json())
    old = rows(c, "SELECT * FROM commands WHERE actor=? AND key=?", actor, b.key)
    if old:
        require(check == old[0]["digest"], 409, "Key already used")
        return dict(ref=old[0]["result"], message="Already received")
    if b.related:
        target = one(c, b.related)
        require(
            member and member["org"] == target["org"] and target["site"] == b.site, 404
        )
    ref = secrets.token_hex(6).upper()
    secret = None if member else secrets.token_urlsafe(24)
    details = b.model_dump_json(
        exclude={"key", "contact", "company", "site"}, exclude_none=True
    )
    sql(
        c,
        "INSERT INTO requests VALUES(?,?,?,?,?,?,?,'Pending',0,?,?,NULL)",
        ref,
        kind,
        member["org"] if member else None,
        b.company,
        b.contact,
        b.site,
        details,
        stamp(),
        digest(secret) if secret else None,
    )
    sql(c, "INSERT INTO commands VALUES(?,?,?,?)", actor, b.key, check, ref)
    event(c, ref, kind + " received", actor)
    return dict(ref=ref, claim=secret, message=kind + " received")


@router.get("/public/sites")
def sites(c=DB):
    return [r["site"] for r in rows(c, "SELECT site FROM sites ORDER BY site")]


@router.post("/public/{kind}")
def intake(kind: str, body: Intake, request: Request, c=DB):
    throttle(c, request)
    require(kind in ("quotes", "cases"), 404)
    require(
        bool(body.journey)
        if kind == "quotes"
        else body.topic and body.description and not body.journey,
        422,
    )
    return create(
        c, body, account(c, request), "Quote" if kind == "quotes" else "Support"
    )


class Claim(Record):
    ref: str
    secret: str


@router.post("/customer/claims")
def claim(body: Claim, c=DB, u=C):
    require(
        sql(
            c,
            "UPDATE requests SET org=?,secret=NULL WHERE ref=? AND secret=? AND verified=? AND org IS NULL AND created>?",
            u["org"],
            body.ref,
            digest(body.secret),
            u["org"],
            stamp() - 7 * 86400,
        ).rowcount,
        404,
        "Check verification, claim and expiry",
    )
    event(c, body.ref, "Linked to organization", "customer:" + u["login"])
    return {"message": "Request linked"}


def expand(c, items, staff=False):
    for x in items:
        if x["kind"] == "Booking":
            x["booking"] = rows(
                c,
                "SELECT quote,shipment,code FROM booking_links LEFT JOIN shipment_codes USING(shipment) WHERE ref=?",
                x["ref"],
            )[0]
            x["phase"] = sql(
                c,
                "SELECT phase FROM milestones WHERE ref=? ORDER BY id DESC LIMIT 1",
                x["ref"],
            ).scalar()
        x["details"] = json.loads(x["details"])
        x.pop("secret", None)
        if not staff:
            if x["kind"] == "Booking":
                x["booking"]["shipment"] = bool(x["booking"]["shipment"])
            for k in ("contact", "verified", "company"):
                x.pop(k, None)
        x["messages"] = rows(
            c,
            "SELECT at,body,private,CASE WHEN author LIKE 'customer:%' THEN 'Customer' ELSE 'Staff' END AS sender FROM messages WHERE ref=? AND private<=? ORDER BY id",
            x["ref"],
            int(staff),
        )
        x["offers"] = rows(
            c, "SELECT * FROM offers WHERE ref=? ORDER BY revision DESC", x["ref"]
        )
    return sorted(
        items,
        key=lambda x: (
            x.get("phase") != "Handling review in progress",
            x["state"] not in ("Pending", "Offer", "Clarification", "Reopened"),
        ),
    )


@router.get("/employee/requests")
def queue(c=DB, u=U):
    permit(u, "SA FM")
    items = rows(
        c,
        "SELECT * FROM requests WHERE ?='SA' OR site=? ORDER BY created DESC",
        u["role"],
        u["site"],
    )
    return expand(c, items, True)


@router.get("/customer/requests")
def mine(c=DB, u=C):
    return dict(
        items=expand(
            c,
            rows(
                c,
                "SELECT * FROM requests WHERE org=? AND (kind!='Booking' OR ref IN (SELECT ref FROM booking_links WHERE owner=?)) ORDER BY created DESC",
                u["org"],
                u["login"],
            ),
        ),
        challenges=rows(
            c,
            """SELECT t.rowid AS id,t.ref,t.otp,t.expires,substr(t.challenge,1,6) AS label,s.code
          FROM tracking_challenges t JOIN booking_links b USING(ref)
          JOIN shipment_codes s USING(shipment) JOIN requests r USING(ref)
          WHERE b.owner=? AND r.org=? AND t.expires>? ORDER BY t.expires DESC""",
            u["login"],
            u["org"],
            stamp(),
        ),
        inbox=rows(
            c,
            "SELECT * FROM inbox WHERE recipient=? AND NOT EXISTS(SELECT 1 FROM booking_links b WHERE b.ref=inbox.ref AND b.owner IS NOT inbox.recipient) ORDER BY id DESC LIMIT 100",
            u["login"],
        ),
    )


@router.post("/customer/inbox/{i}/read")
def read(i: int, c=DB, u=C):
    require(
        sql(
            c, "UPDATE inbox SET seen=1 WHERE id=? AND recipient=?", i, u["login"]
        ).rowcount,
        404,
    )
    return {"message": "Read"}


class Action(Record):
    action: str
    version: int
    note: str = Field(max_length=500)
    amount: int | None = Field(None, gt=0, le=10000000000)
    currency: Literal["INR", "USD", "EUR"] = "INR"
    expires: datetime | None = None


@router.post("/employee/requests/{ref}")
def handle(ref: str, body: Action, c=DB, u=U):
    permit(u, "SA FM")
    r = one(c, ref)
    permit(u, "SA FM", r["site"])
    require(r["version"] == body.version, 409, "Refresh request")
    a = body.action
    if a == "Verify":
        require(
            not r["org"]
            and sql(c, "SELECT 1 FROM organizations WHERE name=?", body.note).scalar(),
            409,
            "Check organization",
        )
        sql(c, "UPDATE requests SET verified=? WHERE ref=?", body.note, ref)
    elif a == "Internal":
        sql(
            c,
            "INSERT INTO messages(ref,at,author,body,private) VALUES(?,?,?,?,1)",
            ref,
            stamp(),
            u["login"],
            body.note,
        )
        audit(c, u["login"], "internal note", ref)
        return {"message": "Private note saved"}
    else:
        permit(u, "FM")
        require(
            r["state"]
            not in (
                "Converted",
                "Accepted",
                "Declined",
                "Closed",
                "Allocated",
                "Withdrawn",
            ),
            409,
        )
        if a == "Offer":
            require(
                r["kind"] == "Quote"
                and body.amount
                and body.expires
                and body.expires.tzinfo
                and body.expires.timestamp() > stamp(),
                422,
                "Check price and validity",
            )
            sql(
                c,
                "INSERT INTO offers VALUES(?,?,?,?,?,?)",
                ref,
                r["version"] + 1,
                body.amount,
                body.currency,
                int(body.expires.timestamp()),
                body.note,
            )
        else:
            require(
                a in ("Clarification", "Reply")
                or a == "Closed"
                and r["kind"] == "Support"
                or a == "Declined"
                and r["kind"] != "Support",
                422,
            )
        sql(c, "UPDATE requests SET state=? WHERE ref=?", a, ref)
        sql(
            c,
            "INSERT INTO messages(ref,at,author,body,private) VALUES(?,?,?,?,0)",
            ref,
            stamp(),
            u["login"],
            body.note,
        )
    event(c, ref, a, u["login"])
    return {"message": "Updated"}


@router.post("/customer/requests/{ref}")
def respond(ref: str, body: Action, c=DB, u=C):
    r = one(c, ref)
    if r["kind"] == "Booking":
        require(
            sql(c, "SELECT owner FROM booking_links WHERE ref=?", ref).scalar()
            == u["login"],
            404,
        )
    require(r["org"] == u["org"], 404)
    require(r["version"] == body.version, 409, "Refresh request")
    if body.action == "Accept":
        require(
            r["state"] == "Offer"
            and sql(
                c,
                "SELECT expires FROM offers WHERE ref=? ORDER BY revision DESC LIMIT 1",
                ref,
            ).scalar()
            > stamp(),
            409,
            "Offer expired or superseded",
        )
        state = "Accepted"
    else:
        require(
            body.action == "Reply"
            and r["state"]
            not in ("Converted", "Accepted", "Declined", "Withdrawn", "Allocated"),
            409,
        )
        state = "Reopened" if r["state"] == "Closed" else "Pending"
    sql(
        c,
        "INSERT INTO messages(ref,at,author,body,private) VALUES(?,?,?,?,0)",
        ref,
        stamp(),
        "customer:" + u["login"],
        body.note,
    )
    sql(c, "UPDATE requests SET state=? WHERE ref=?", state, ref)
    event(c, ref, state, "customer:" + u["login"])
    return {"message": state}
