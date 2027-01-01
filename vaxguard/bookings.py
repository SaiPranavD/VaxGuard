import json
from datetime import datetime

from pydantic import Field

from .auth import DB, APIRouter, U, permit, require, sql
from .commerce import Intake, Record, create, event, one, stamp
from .customers import C
from .inventory import find
from .transport import Plan, reserve

router = APIRouter(prefix="/api/v1")


class Version(Record):
    version: int


class Allocate(Version):
    slice: int = Field(gt=0)
    destination: str
    vehicle: str
    carrier: str


def submit(c, b, u, source=None):
    require(b.journey and not b.topic and not b.description, 422)
    result = create(c, b, u, "Booking")
    r = one(c, result["ref"])
    require(r["kind"] == "Booking" and r["org"] == u["org"], 409)
    if result["message"] != "Already received":
        sql(
            c,
            "INSERT INTO booking_links(ref,quote,owner) VALUES(?,?,?)",
            r["ref"],
            source,
            u["login"],
        )
    return result


@router.post("/customer/bookings")
def book(body: Intake, c=DB, u=C):
    return submit(c, body, u)


@router.post("/customer/quotes/{ref}/book")
def convert(ref: str, body: Version, c=DB, u=C):
    r = one(c, ref)
    require(r["org"] == u["org"], 404)
    require(
        r["state"] == "Accepted" and r["version"] == body.version,
        409,
        "Offer not accepted or already used",
    )
    require(
        sql(
            c,
            "SELECT expires FROM offers WHERE ref=? ORDER BY revision DESC LIMIT 1",
            ref,
        ).scalar()
        > stamp(),
        409,
        "Quote expired",
    )
    b = Intake(
        key="conversion-" + ref,
        site=r["site"],
        company=u["org"],
        contact=r["contact"],
        **json.loads(r["details"]),
    )
    result = submit(c, b, u, ref)
    sql(c, "UPDATE requests SET state='Converted' WHERE ref=?", ref)
    event(c, ref, "Converted to booking", "customer:" + u["login"])
    return result


@router.post("/customer/bookings/{ref}/withdraw")
def withdraw(ref: str, body: Version, c=DB, u=C):
    require(
        sql(c, "SELECT owner FROM booking_links WHERE ref=?", ref).scalar()
        == u["login"],
        404,
    )
    r = one(c, ref)
    require(r["org"] == u["org"] and r["kind"] == "Booking", 404)
    require(
        r["version"] == body.version
        and r["state"] in ("Pending", "Clarification", "Reply"),
        409,
        "Contact support for changes",
    )
    sql(c, "UPDATE requests SET state='Withdrawn' WHERE ref=?", ref)
    event(c, ref, "Booking withdrawn", "customer:" + u["login"])
    return {"message": "Withdrawn"}


@router.post("/employee/bookings/{ref}/allocate")
def allocate(ref: str, body: Allocate, c=DB, u=U):
    r = one(c, ref)
    permit(u, "FM", r["site"])
    require(
        r["kind"] == "Booking"
        and r["version"] == body.version
        and r["state"] in ("Pending", "Reply", "Clarification"),
        409,
        "Request changed",
    )
    j = json.loads(r["details"])["journey"]
    x = find(c, u, body.slice)
    require(
        datetime.fromisoformat(j["until"]).timestamp() > stamp(),
        409,
        "Pickup window expired",
    )
    require(
        x["product"] == j["product"]
        and x["status"] == "Available"
        and x["low"] == j["low"]
        and x["high"] == j["high"],
        409,
        "Check product, approved storage profile and available stock",
    )
    require(
        sql(c, "SELECT site FROM units WHERE unit=?", body.destination).scalar()
        == j["destination"],
        409,
        "Destination differs from request",
    )
    trip = reserve(
        Plan(quantity=j["units"], **body.model_dump(exclude={"version"})), c, u
    )
    sql(c, "UPDATE booking_links SET shipment=? WHERE ref=?", trip["shipment"], ref)
    sql(c, "UPDATE requests SET state='Allocated' WHERE ref=?", ref)
    from .tracking import milestone

    milestone(c, trip["shipment"], "Shipment planned", "planned")
    return trip
