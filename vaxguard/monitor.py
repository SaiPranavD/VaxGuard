import asyncio
from fastapi import WebSocket, WebSocketDisconnect, HTTPException
from .auth import APIRouter, DB, U, rows, sql, permit, identity
from .telemetry import now, clock
from .registry import policy

router=APIRouter(prefix="/api/v1")


@router.get("/monitor")
def monitor(c=DB,u=U):
    permit(u,"SA FM CO")
    query="SELECT unit,site,sensor,low,high,region,vehicle FROM units JOIN sites USING(site)"
    args=[]
    if u["role"]!="SA":
        query+=" WHERE site=?"
        args.append(u["site"])
    if u["role"]=="CO":
        query+=" AND officer=?"
        args.append(u["login"])
    units=rows(c,query,*args)
    at=now(c)
    p=policy(c)
    for x in units:
        history=rows(c,"""SELECT at,temp,power,door,battery,humidity,source FROM readings
            WHERE sensor=? ORDER BY at DESC,id DESC LIMIT 120""",x["sensor"])
        x["history"]=history[::-1]
        last=history[0] if history else None
        x["status"]="Stale" if not last or at-last["at"]>=p.heartbeat_s else (
            "Critical" if not last["power"] or not x["low"]<=last["temp"]<=x["high"] else "Normal")
        predictions=rows(c,"SELECT * FROM predictions WHERE sensor=?",x["sensor"])
        x["forecast"]=predictions[0] if predictions and x["status"]!="Stale" else None
    return dict(units=units,at=at,simulation=bool(clock(c)))


@router.websocket("/events")
async def events(ws:WebSocket):
    if ws.headers.get("origin")!="http://"+ws.headers.get("host",""):
        await ws.close()
        return
    await ws.accept()
    last=None
    try:
        while True:
            with ws.app.state.engine.connect() as c:
                u=identity(c,ws.app.state,ws.cookies.get("vg"))
                permit(u,"SA FM CO")
            await ws.send_json({"refresh":True})
            await asyncio.sleep(1)
    except HTTPException:
        await ws.close(code=1008)
    except (WebSocketDisconnect,RuntimeError):
        return
