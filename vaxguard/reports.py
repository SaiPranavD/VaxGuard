import csv
import hashlib
import io
import time

from fastapi import Request, Response
from pydantic import ValidationError

from .auth import DB, APIRouter, U, audit, permit, require, rows, sql
from .telemetry import Reading, clock, ingest

router = APIRouter(prefix="/api/v1")


@router.post("/imports")
async def preview(request: Request, c=DB, u=U):
    permit(u, "SA")
    require(request.app.state.demo)
    require(not clock(c), 409, "Reset the demo before previewing")
    raw = bytearray()
    async for part in request.stream():
        require(len(raw) + len(part) <= 2_000_000, 413, "Maximum 2 MB")
        raw.extend(part)
    digest = hashlib.sha256(raw).hexdigest()
    parsed = []
    errors = []
    seen = set()
    sensors = {r["sensor"] for r in rows(c, "SELECT sensor FROM units")}
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
        fields = reader.fieldnames or []
        require(
            len(set(fields)) == len(fields)
            and {"sensor_id", "message_id", "observed_at", "temperature_c"}
            <= set(fields)
            <= set(Reading.model_fields),
            422,
            "Check CSV headers",
        )
        for n, row in enumerate(reader, 2):
            require(n <= 10001, 413, "Maximum 10000 readings")
            try:
                r = Reading.model_validate(row)
                key = (r.sensor_id, r.message_id)
                if (
                    key in seen
                    or r.sensor_id not in sensors
                    or not 0 < r.observed_at <= 4102444800
                ):
                    raise ValueError
                seen.add(key)
                parsed.append((r.observed_at, r.model_dump_json()))
            except (ValidationError, ValueError):
                errors.append(n)
    except (UnicodeError, csv.Error):
        require(False, 422, "Use UTF-8 CSV")
    require(parsed or errors, 422, "No records")
    if parsed and not errors:
        sql(c, "DELETE FROM staged")
        c.exec_driver_sql(
            "INSERT INTO staged VALUES(?,?,?,?)",
            [(i, digest, t, j) for i, (t, j) in enumerate(sorted(parsed))],
        )
    audit(c, u["login"], "preview", digest)
    return dict(
        digest=digest,
        accepted=len(parsed),
        errors=errors,
        preview=[j for t, j in parsed[:4]],
    )


@router.post("/imports/{digest}/{speed}")
def replay(digest: str, speed: int, request: Request, c=DB, u=U):
    permit(u, "SA")
    require(request.app.state.demo and speed in (1, 60))
    start = sql(c, "SELECT min(at) FROM staged WHERE digest=?", digest).scalar()
    require(start and not clock(c), 409, "Reset previous run and preview again")
    sql(c, "INSERT INTO clock VALUES(1,'CSV',?,?,?,0,1)", speed, start, time.time())
    audit(c, u["login"], "replay", digest)
    return {"message": "Started imported history"}


def play(c, state):
    step = state["step"]
    row = sql(c, "SELECT payload FROM staged WHERE seq=?", step).scalar()
    ingest(c, Reading.model_validate_json(row), "imported")
    nxt = sql(c, "SELECT at FROM staged WHERE seq=?", step + 1).scalar()
    if nxt is None:
        sql(c, "UPDATE clock SET running=0")
    else:
        sql(
            c,
            "UPDATE clock SET step=step+1,virtual=?,due=due+?",
            nxt,
            (nxt - state["virtual"]) / state["speed"],
        )


def safe(v):
    if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + v
    return v


@router.get("/reports")
def report(
    request: Request,
    kind: str = "temperature",
    site: str = "",
    start: int = 0,
    end: int = 4102444800,
    export: bool = False,
    c=DB,
    u=U,
):
    permit(u, "SA FM CO")
    tables = {
        "temperature": (
            "readings JOIN units USING(sensor)",
            "site,unit,at,temp,low,high,power,source",
            "at",
        ),
        "compliance": (
            "readings JOIN units USING(sensor)",
            "site,unit,count(*) AS samples,sum(temp BETWEEN low AND high) AS within_limits",
            "at",
        ),
        "equipment": (
            "readings JOIN units USING(sensor)",
            "site,unit,min(temp) AS minimum,max(temp) AS maximum,sum(1-power) AS outage_samples",
            "at",
        ),
        "facility": (
            "readings JOIN units USING(sensor)",
            "site,count(distinct unit) AS units,count(*) AS samples",
            "at",
        ),
        "incidents": (
            "incidents JOIN units USING(unit)",
            "site,unit,opened,reason,severity,owner,state,closed",
            "opened",
        ),
        "maintenance": (
            "actions JOIN incidents ON incident=id JOIN units USING(unit)",
            "site,unit,actor,at,note,action",
            "at",
        ),
        "expiry": (
            "stock JOIN units USING(unit) JOIN lots USING(lot)",
            "site,unit,lot,product,qty,status,expiry,since",
            "since",
        ),
        "excursions": (
            "incidents JOIN units USING(unit)",
            "site,unit,opened,reason,severity,closed",
            "opened",
        ),
        "response": (
            "actions JOIN incidents ON incident=id JOIN units USING(unit)",
            "site,unit,opened,actor,action,at-opened AS elapsed_s,note",
            "at",
        ),
        "stock": (
            "stock JOIN units USING(unit) JOIN lots USING(lot)",
            "site,unit,lot,product,qty,status,expiry,since",
            "since",
        ),
        "exposure": (
            "exposures JOIN incidents ON incident=id JOIN units USING(unit)",
            "site,unit,incident,slice,at,status",
            "at",
        ),
        "shipments": (
            "shipments JOIN units ON origin=unit",
            "site,origin,destination,created,state,carrier",
            "created",
        ),
        "forecast": (
            "forecast_log JOIN units USING(sensor)",
            "site,unit,at,eta,observed,abs(observed-at-eta) AS error_seconds",
            "at",
        ),
    }
    require(kind in tables and start <= end, 422)
    table, columns, ts = tables[kind]
    query = "SELECT " + columns + " FROM " + table + " WHERE " + ts + " BETWEEN ? AND ?"
    args = [start, end]
    if u["role"] != "SA":
        permit(u, "FM CO", site or u["site"])
        site = u["site"]
    if site:
        query += " AND site=?"
        args.append(site)
    if u["role"] == "CO":
        query += " AND officer=?"
        args.append(u["login"])
    if kind == "maintenance":
        query += " AND action IN ('Repair','Assign')"
    if kind == "excursions":
        query += " AND reason LIKE '%Excursion%'"
    if kind in ("equipment", "facility", "compliance"):
        query += " GROUP BY site" + ("" if kind == "facility" else ",unit")
    query += " ORDER BY " + ts + " DESC LIMIT 1000"
    records = rows(c, query, *args)
    if not export:
        return dict(Records=records, demo=request.app.state.demo)
    audit(c, u["login"], "export", kind)
    stream = io.StringIO()
    writer = csv.writer(stream)
    if records:
        writer.writerow(records[0])
        writer.writerows([safe(v) for v in r.values()] for r in records)
    return Response(
        stream.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=" + kind + ".csv"},
    )
