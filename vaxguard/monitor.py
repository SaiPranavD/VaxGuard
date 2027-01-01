import asyncio

from fastapi import HTTPException, WebSocket, WebSocketDisconnect

from .auth import DB, APIRouter, U, identity, permit, rows
from .registry import policy
from .telemetry import clock, now

router = APIRouter(prefix="/api/v1")


@router.get("/monitor")
def monitor(selected: str = "", c=DB, u=U):
    permit(u, "SA FM CO")
    query = "SELECT unit,site,sensor,low,high,region,vehicle FROM units JOIN sites USING(site)"
    args = []
    if u["role"] != "SA":
        query += " WHERE site=?"
        args.append(u["site"])
    if u["role"] == "CO":
        query += " AND officer=?"
        args.append(u["login"])
    units = rows(c, query, *args)
    at = now(c)
    p = policy(c)
    predictions = {r["sensor"]: r for r in rows(c, "SELECT * FROM predictions")}
    latest = {
        r["sensor"]: r
        for r in rows(
            c,
            """SELECT sensor,at,temp,power,door,battery,humidity,source FROM readings
        WHERE id IN (SELECT (SELECT id FROM readings r WHERE r.sensor=x.sensor ORDER BY at DESC,id DESC LIMIT 1) FROM units x)""",
        )
    }
    if not selected and units:
        selected = units[0]["unit"]
    cases = {
        r["unit"]: r
        for r in rows(
            c,
            "SELECT unit,id,reason,owner,state,severity FROM incidents WHERE closed IS NULL",
        )
    }
    stock = {
        r["unit"]: r
        for r in rows(
            c,
            "SELECT unit,sum(qty) AS doses,sum(CASE WHEN status IN ('Quarantine','Hold') THEN qty ELSE 0 END) AS held FROM stock GROUP BY unit",
        )
    }
    trips = {
        r["vehicle"]
        for r in rows(c, "SELECT vehicle FROM shipments WHERE state='Dispatched'")
    }
    for x in units:
        x["incident"] = cases.get(x["unit"])
        x["doses"] = stock.get(x["unit"], {}).get("doses", 0)
        x["held"] = stock.get(x["unit"], {}).get("held", 0)
        x["transit"] = x["unit"] in trips
        history = [latest[x["sensor"]]] if x["sensor"] in latest else []
        if x["unit"] == selected:
            history = rows(
                c,
                """SELECT at,temp,power,door,battery,humidity,source FROM readings
                WHERE sensor=? ORDER BY at DESC,id DESC LIMIT 120""",
                x["sensor"],
            )
        x["history"] = history[::-1]
        last = history[0] if history else None
        x["status"] = (
            "Stale"
            if not last or at - last["at"] >= p.heartbeat_s
            else (
                "Critical"
                if not last["power"] or not x["low"] <= last["temp"] <= x["high"]
                else "Normal"
            )
        )
        x["forecast"] = predictions.get(x["sensor"]) if x["status"] != "Stale" else None
    return dict(units=units, at=at, simulation=bool(clock(c)))


@router.websocket("/events")
async def events(ws: WebSocket):
    if ws.headers.get("origin") != "http://" + ws.headers.get("host", ""):
        await ws.close()
        return
    await ws.accept()
    ws.app.state.sockets += 1
    try:
        while True:
            with ws.app.state.engine.connect() as c:
                u = identity(c, ws.app.state, ws.cookies.get(ws.app.state.cookie))
                permit(u, "SA FM CO")
            await ws.send_json({"refresh": True})
            await asyncio.sleep(1)
    except HTTPException:
        try:
            await ws.close(code=1008)
        except WebSocketDisconnect:
            return
    except (WebSocketDisconnect, RuntimeError):
        return
    finally:
        ws.app.state.sockets -= 1
