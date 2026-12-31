import hashlib
import json
import secrets
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .auth import DB, APIRouter, U, audit, permit, require, rows, sql

router = APIRouter(prefix="/api/v1")


class Record(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        str_min_length=1,
        str_max_length=64,
        allow_inf_nan=False,
        extra="forbid",
    )


class Facility(Record):
    site: str
    region: str
    kind: Literal[
        "Manufacturer",
        "Central",
        "Regional",
        "District",
        "Hospital",
        "Clinic",
        "Village",
    ]
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    hours: str = "24h"


class Unit(Record):
    unit: str
    site: str
    sensor: str
    officer: str
    capacity: int = Field(gt=0)
    low: float = 2
    high: float = 8
    vehicle: bool = False


class Limits(Record):
    unit: str
    revision: int = 0
    capacity: int = Field(gt=0)
    low: float
    high: float


@router.post("/limits")
def limits(body: Limits, c=DB, u=U):
    from .inventory import space
    from .telemetry import now

    permit(u, "SA")
    current = rows(c, "SELECT low,high,capacity FROM units WHERE unit=?", body.unit)
    require(current, 404)
    require(body.low < body.high, 422, "Low must be below high")
    revision = sql(
        c, "SELECT count(*) FROM unit_history WHERE unit=?", body.unit
    ).scalar()
    require(revision == body.revision, 409, "Check unit revision")
    require(
        current[0]["capacity"] - space(c, body.unit) <= body.capacity,
        409,
        "Capacity already committed",
    )
    require(
        not sql(
            c,
            """SELECT 1 FROM stock JOIN lots USING(lot) WHERE unit=? AND qty>0
        AND (low>? OR high<?)""",
            body.unit,
            body.low,
            body.high,
        ).scalar(),
        409,
        "Incompatible stored profile",
    )
    require(
        not sql(
            c,
            "SELECT 1 FROM shipments WHERE state!='Received' AND ? IN (destination,vehicle,origin)",
            body.unit,
        ).scalar(),
        409,
        "Active transfer",
    )
    sql(
        c,
        "INSERT INTO unit_history VALUES(?,?,?,?,?,?)",
        body.unit,
        revision + 1,
        now(c),
        u["login"],
        json.dumps(current[0]),
        body.model_dump_json(),
    )
    sql(
        c,
        "UPDATE units SET low=?,high=?,capacity=? WHERE unit=?",
        body.low,
        body.high,
        body.capacity,
        body.unit,
    )
    sql(
        c,
        "DELETE FROM risk WHERE sensor=(SELECT sensor FROM units WHERE unit=?)",
        body.unit,
    )
    audit(c, u["login"], "limits", body.unit, changes={"revision": revision + 1})
    return {"message": "Updated equipment limits"}


class Policy(Record):
    version: int = 0
    interval_s: int = Field(default=5, ge=1)
    heartbeat_s: int = Field(default=30, ge=2)
    exposure_s: int = Field(default=60, gt=0)
    escalation_s: int = Field(default=120, gt=0)
    reminder_s: int = Field(default=300, gt=0)
    delivery: Literal["Inbox", "Inbox + simulated SMS", "Inbox + simulated email"] = (
        "Inbox"
    )
    low_stock: int = Field(default=10, ge=0)
    expiry_days: int = Field(default=30, ge=1)
    forecast_samples: int = Field(default=6, ge=3, le=120)
    min_trend_c: float = Field(default=0.3, gt=0)
    horizon_s: int = Field(default=600, gt=0)
    archive_days: int = Field(default=30, ge=1, le=3650)
    summary_days: int = Field(default=365, ge=1, le=3650)
    max_storage_mb: int = Field(default=2048, ge=16)
    retention_days: int = Field(default=7, ge=1)


def policy(c):
    raw = sql(c, "SELECT data FROM policies ORDER BY version DESC LIMIT 1").scalar()
    return Policy.model_validate_json(raw) if raw else Policy()


def form(path, model, values=None):
    return dict(
        path=path, fields=model.model_json_schema()["properties"], values=values or {}
    )


def digest(key):
    return hashlib.sha256(key.encode()).hexdigest()


@router.get("/registry")
def registry(c=DB, u=U):
    permit(u, "SA FM CO")
    clause = "" if u["role"] == "SA" else " WHERE site=?"
    args = () if not clause else (u["site"],)
    forms = (
        [
            form("facilities", Facility),
            form("equipment", Unit),
            form("limits", Limits),
            form("settings", Policy, policy(c).model_dump()),
        ]
        if not clause
        else []
    )
    sites = rows(c, "SELECT * FROM sites" + clause, *args)
    if u["role"] == "CO":
        clause += " AND officer=?"
        args += (u["login"],)
    return dict(
        forms=forms,
        Facilities=sites,
        Equipment=rows(
            c,
            "SELECT unit,site,sensor,officer,capacity,low,high,vehicle,(SELECT count(*) FROM unit_history h WHERE h.unit=units.unit) AS revision FROM units"
            + clause,
            *args,
        ),
    )


@router.post("/facilities")
def facility(body: Facility, c=DB, u=U):
    permit(u, "SA")
    sql(c, "INSERT INTO sites VALUES(?,?,?,?,?,?)", *body.model_dump().values())
    audit(c, u["login"], "register", body.site)
    return {"message": "Site registered"}


@router.post("/equipment")
def equipment(body: Unit, c=DB, u=U):
    permit(u, "SA")
    require(
        body.low < body.high
        and sql(
            c,
            "SELECT 1 FROM users WHERE login=? AND site=? AND role='CO' AND active=1",
            body.officer,
            body.site,
        ).scalar(),
        422,
        "Check limits and active officer assignment",
    )
    key = secrets.token_urlsafe()
    sql(
        c,
        "INSERT INTO units VALUES(?,?,?,?,?,?,?,?,?)",
        body.unit,
        body.site,
        body.sensor,
        digest(key),
        body.officer,
        body.capacity,
        body.low,
        body.high,
        body.vehicle,
    )
    audit(c, u["login"], "assign", body.unit, changes={"capacity": body.capacity})
    return {"message": "Save this device key now: " + key, "key": key}


@router.post("/settings")
def settings(body: Policy, c=DB, u=U):
    permit(u, "SA")
    require(body.version == policy(c).version, 409, "Reload settings")
    require(
        body.summary_days >= body.archive_days,
        422,
        "Retain summaries through the archive period",
    )
    require(
        body.heartbeat_s > body.interval_s, 422, "Heartbeat timeout must exceed cadence"
    )
    body.version += 1
    sql(c, "INSERT INTO policies VALUES(?,?)", body.version, body.model_dump_json())
    audit(c, u["login"], "settings", "policies", changes={"revision": body.version})
    return {"message": "Saved policy version " + str(body.version)}
