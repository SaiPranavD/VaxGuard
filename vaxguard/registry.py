import hashlib
import json
import secrets
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
from .auth import APIRouter, DB, U, sql, rows, require, permit, audit

router = APIRouter(prefix="/api/v1")


class Record(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, str_min_length=1, str_max_length=64, allow_inf_nan=False, extra="forbid")


class Facility(Record):
    site: str
    region: str
    kind: Literal["Manufacturer","Central","Regional","District","Hospital","Clinic","Village"]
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


class Policy(Record):
    version: int = 0
    interval_s: int = Field(default=5, ge=1)
    heartbeat_s: int = Field(default=30, ge=2)
    exposure_s: int = Field(default=60, gt=0)
    escalation_s: int = Field(default=120, gt=0)
    reminder_s: int = Field(default=300, gt=0)
    delivery: Literal["Inbox","Inbox + simulated SMS","Inbox + simulated email"] = "Inbox"
    low_stock: int = Field(default=10, ge=0)
    expiry_days: int = Field(default=30, ge=1)
    forecast_samples: int = Field(default=6, ge=3, le=120)
    horizon_s: int = Field(default=600, gt=0)
    retention_days: int = Field(default=7, ge=1)


def policy(c):
    raw = sql(c,"SELECT data FROM policies ORDER BY version DESC LIMIT 1").scalar()
    return Policy.model_validate_json(raw) if raw else Policy()


def form(path, model, values=None):
    return dict(path=path, fields=model.model_json_schema()["properties"], values=values or {})


def digest(key):
    return hashlib.sha256(key.encode()).hexdigest()


@router.get("/registry")
def registry(c=DB,u=U):
    permit(u,"SA FM CO")
    clause = "" if u["role"]=="SA" else " WHERE site=?"
    args = () if not clause else (u["site"],)
    forms = [form("facilities", Facility),form("equipment",Unit),
             form("settings", Policy, policy(c).model_dump())] if not clause else []
    sites = rows(c,"SELECT * FROM sites"+clause,*args)
    if u["role"]=="CO":
        clause += " AND officer=?"
        args += (u["login"],)
    return dict(forms=forms,Facilities=sites,Equipment=rows(c,
        "SELECT unit,site,sensor,officer,capacity,low,high,vehicle FROM units"+clause,*args))


@router.post("/facilities")
def facility(body: Facility,c=DB,u=U):
    permit(u,"SA")
    sql(c,"INSERT INTO sites VALUES(?,?,?,?,?,?)",*body.model_dump().values())
    audit(c,u["login"],"register",body.site)
    return {"message":"Site registered"}


@router.post("/equipment")
def equipment(body: Unit,c=DB,u=U):
    permit(u,"SA")
    require(body.low<body.high and sql(c,"SELECT 1 FROM users WHERE login=? AND site=? AND role='CO' AND active=1",
            body.officer,body.site).scalar(),422,"Check limits and active officer assignment")
    key = secrets.token_urlsafe()
    sql(c,"INSERT INTO units VALUES(?,?,?,?,?,?,?,?,?)",body.unit,body.site,body.sensor,digest(key),
        body.officer,body.capacity,body.low,body.high,body.vehicle)
    audit(c,u["login"],"assign",body.unit,changes={"capacity":body.capacity})
    return {"message":"Save this device key now: "+key,"key":key}


@router.post("/settings")
def settings(body: Policy,c=DB,u=U):
    permit(u,"SA")
    require(body.version==policy(c).version,409,"Reload settings")
    require(body.heartbeat_s>body.interval_s,422,"Heartbeat timeout must exceed cadence")
    body.version+=1
    sql(c,"INSERT INTO policies VALUES(?,?)",body.version,body.model_dump_json())
    audit(c,u["login"],"settings","policies",changes={"revision":body.version})
    return {"message":"Saved policy version "+str(body.version)}
