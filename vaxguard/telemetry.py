import json
import time
import zlib
import hashlib
from typing import Literal
from fastapi import Request, Header
from pydantic import Field
from .registry import Record, policy, form, digest
from .auth import APIRouter, DB, U, sql, rows, require, permit, audit

router = APIRouter(prefix="/api/v1")


class Reading(Record):
    sensor_id: str
    message_id: str
    observed_at: int
    temperature_c: float = Field(ge=-150,le=100)
    power: bool = True
    door_open: bool = False
    battery_pct: float = Field(default=100,ge=0,le=100)
    humidity_pct: float = Field(default=50,ge=0,le=100)


class Scenario(Record):
    action: Literal["Start","Pause","Resume","Stop","Reset"]
    scenario: Literal["Normal","Forecast","Power loss","Disconnect","Escalation","Transit","Quarantine","Relocation","Freeze","Door","Multiple"]
    speed: Literal["1","60"] = "1"
    confirmation: str = "none"


def clock(c):
    return rows(c,"SELECT * FROM clock WHERE id=1")


def now(c):
    state=clock(c)
    return state[0]["virtual"] if state else int(time.time())


def ingest(c,r,source):
    previous=rows(c,"SELECT * FROM readings WHERE sensor=? AND message=?",r.sensor_id,r.message_id)
    if previous:
        old=previous[0]
        require((old["at"],old["temp"],old["power"],old["door"],old["battery"],old["humidity"])==
                (r.observed_at,r.temperature_c,r.power,r.door_open,r.battery_pct,r.humidity_pct),409,"Message conflict")
        return {"reading_id":old["id"],"duplicate":True}
    result=sql(c,"""INSERT INTO readings(sensor,message,at,received,temp,power,door,battery,humidity,source)
        VALUES(?,?,?,?,?,?,?,?,?,?)""",r.sensor_id,r.message_id,r.observed_at,int(time.time()),r.temperature_c,
        r.power,r.door_open,r.battery_pct,r.humidity_pct,source)
    from .incidents import evaluate
    evaluate(c,r,result.lastrowid)
    return {"reading_id":result.lastrowid,"duplicate":False}


@router.post("/readings")
def receive(body: Reading,request: Request,x_device_key: str=Header(),c=DB):
    require(not request.app.state.demo)
    require(sql(c,"SELECT 1 FROM units WHERE sensor=? AND credential=?",body.sensor_id,digest(x_device_key)).scalar())
    require(now(c)-86400<=body.observed_at<=now(c)+5,422,"Outside live window")
    return ingest(c,body,"device")


@router.get("/system")
def diagnostics(request: Request,c=DB,u=U):
    permit(u,"SA")
    h=rows(c,"SELECT * FROM health")[0]
    status=dict(pending=sql(c,"SELECT count(*) FROM incidents WHERE closed IS NULL").scalar(),api="Online",database="Online",worker="Running" if time.time()-h["heartbeat"]<4 else "Stale",
                last_sample_utc=sql(c,"SELECT MAX(received) FROM readings").scalar(),
                database_bytes=sql(c,"pragma page_count").scalar()*sql(c,"pragma page_size").scalar(),
                failures=h["failures"],last_error=h["error"])
    return dict(forms=[form("simulation",Scenario)] if request.app.state.demo else [],
        Diagnostics=[status],Simulation=clock(c),Audit=rows(c,"SELECT occurred_at,actor,action,target,outcome FROM audit_event ORDER BY id DESC LIMIT 50"))


@router.post("/simulation")
def control(body: Scenario,request: Request,c=DB,u=U):
    permit(u,"SA")
    require(request.app.state.demo)
    if body.action=="Start":
        require(not clock(c),409,"Reset the previous run first")
        require(sql(c,"SELECT count(*) FROM units").scalar(),409,"Register equipment first")
        sql(c,"INSERT INTO clock VALUES(1,?,?,?,?,0,1)",body.scenario,int(body.speed),int(time.time()),time.time())
    elif body.action=="Reset":
        require(body.confirmation=="RESET-DEMO",422,"Type RESET-DEMO to clear demo readings, incidents and inventory")
        for table in ("staged","predictions","custody","shipments","decisions","exposures","movements","stock","lots","actions","notices","incidents","risk","clock","readings","hourly","archive"):
            sql(c,"DELETE FROM "+table)
    else:
        require(clock(c),409,"Start first")
        sql(c,"UPDATE clock SET running=?,due=?",body.action=="Resume",time.time())
    audit(c,u["login"],body.action,"simulation")
    return {"message":"Simulation updated"}


def compact(c,cutoff):
    # Archive one complete unprotected bucket per pass. Keep recent evidence online.
    bucket=rows(c,"""SELECT sensor,at/3600 AS hour,source FROM readings
        WHERE at<? AND pinned=0 ORDER BY at LIMIT 1""",cutoff-3600)
    if not bucket:
        return
    key=tuple(bucket[0].values())
    where="sensor=? AND at/3600=? AND source=? AND pinned=0"
    group=rows(c,"SELECT * FROM readings WHERE "+where,*key)
    raw=json.dumps(group).encode()
    blob=zlib.compress(raw)
    sql(c,"INSERT INTO archive VALUES(?,?,?,?,?)",*key,blob,hashlib.sha256(raw).hexdigest())
    saved=sql(c,"SELECT payload FROM archive WHERE sensor=? AND hour=? AND source=?",*key).scalar()
    if zlib.decompress(saved)!=raw:
        raise ValueError("Archive verification failed")
    values=[x["temp"] for x in group]
    sql(c,"INSERT INTO hourly VALUES(?,?,?,?,?,?,?)",*key,len(values),min(values),max(values),sum(values)/len(values))
    sql(c,"DELETE FROM readings WHERE "+where,*key)
    sql(c,"DELETE FROM archive WHERE hour<?",(cutoff-30*86400)//3600)
    sql(c,"DELETE FROM hourly WHERE hour<?",(cutoff-365*86400)//3600)


def generate(c,state,p):
    units=rows(c,"SELECT * FROM units ORDER BY unit")
    scenario=state["scenario"]
    for i,x in enumerate(units):
        n=state["step"]
        target=(x["vehicle"] if scenario=="Transit" else i==0 or scenario=="Multiple")
        fault=target and n>=8 and n<80
        if fault and scenario=="Disconnect":
            continue
        temp=5+(n%4)*.05
        if fault and scenario not in ("Normal","Door"):
            temp+=min(10,(n-7)*.25)*(-1 if scenario=="Freeze" else 1)
        ingest(c,Reading(sensor_id=x["sensor"],message_id=str(n),observed_at=state["virtual"],
               temperature_c=temp,power=not(fault and scenario in ("Power loss","Escalation","Multiple")),
               door_open=fault and scenario=="Door"),"simulated")
    sql(c,"UPDATE clock SET step=step+1, virtual=virtual+?, due=due+?",p.interval_s,p.interval_s/state["speed"])


def tick(engine):
    with engine.begin() as c:
        sql(c,"BEGIN IMMEDIATE")
        p=policy(c)
        for _ in range(20):
            state=clock(c)
            if not state or not state[0]["running"] or state[0]["due"]>time.time():
                break
            if state[0]["scenario"]=="CSV":
                from .reports import play
                play(c,state[0])
            else:
                generate(c,state[0],p)
        from .incidents import deadlines
        deadlines(c,now(c),p)
        if sql(c,"SELECT compacted FROM health").scalar()<time.time()-60:
            for _ in range(10):
                compact(c,now(c)-p.retention_days*86400)
            sql(c,"UPDATE health SET compacted=?",int(time.time()))
        sql(c,"UPDATE health SET heartbeat=?",time.time())


def worker(engine,stop):
    while not stop.wait(.5):
        try:
            tick(engine)
        except Exception as error:
            try:
                with engine.begin() as c:
                    sql(c,"UPDATE health SET failures=failures+1,error=?",type(error).__name__)
            except Exception:
                import logging
                logging.exception("Worker database unavailable")
            stop.wait(2)
