"""Opt-in private Telegram delivery for training shipments only."""

import json
import os
from datetime import datetime, UTC
from urllib.request import Request, urlopen
from .auth import rows, sql


def send(token, chat, message):
    req = Request(
        "https://api.telegram.org/bot" + token + "/sendMessage",
        data=json.dumps(dict(chat_id=chat, text=message)).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(req, timeout=6) as response:
        return json.load(response).get("ok") is True


def deliver(engine, token, contacts):
    with engine.begin() as c:
        sql(c, "BEGIN IMMEDIATE")
        pending = rows(
            c,
            """SELECT j.id,j.actor,j.action,j.at,w.temp,w.kind,s.vehicle,n.code,l.low,l.high
          FROM journal j JOIN watches w ON j.watch=w.id JOIN shipments s ON w.shipment=s.id
          JOIN shipment_codes n ON n.shipment=s.id JOIN stock x ON s.slice=x.id JOIN lots l USING(lot)
          JOIN users u ON u.login=j.actor AND u.active=1
          WHERE j.delivery='In-app' AND (w.recovered IS NULL OR w.ack IS NULL) ORDER BY j.id""",
        )
        event = next(
            (x for x in pending if str(contacts.get(x["actor"], "")).isdigit()), None
        )
        if not event:
            return
        sql(
            c,
            "UPDATE journal SET delivery='In-app · Telegram unconfirmed' WHERE id=?",
            event["id"],
        )
    temp = "Unknown" if event["temp"] is None else str(event["temp"]) + " °C"
    message = f"""VaxGuard AI · SIMULATED INCIDENT
{event["action"]} · #{event["code"]} · {event["vehicle"]}
{temp} · Range {event["low"]}–{event["high"]} °C
Simulation time {datetime.fromtimestamp(event["at"], UTC).isoformat()}
Open Employee portal → Alerts & Incidents to acknowledge or record action."""
    try:
        ok = send(token, contacts[event["actor"]], message)
    except Exception:
        return  # ambiguous result, never blindly redeliver or log credentials
    if ok:
        with engine.begin() as c:
            sql(
                c,
                "UPDATE journal SET delivery='In-app · Telegram accepted' WHERE id=?",
                event["id"],
            )


def run(engine, stop):
    token = os.environ.get("VAXGUARD_TELEGRAM_TOKEN")
    if not token:
        return
    while not stop.wait(1):
        try:
            deliver(
                engine,
                token,
                json.loads(os.environ.get("VAXGUARD_TELEGRAM_CHATS", "{}")),
            )
        except Exception:
            stop.wait(4)
