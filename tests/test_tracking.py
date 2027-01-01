from test_bookings import prepared, allocate
from test_stock import login
from test_requests import base
from vaxguard.telemetry import Reading, ingest, now, sql


def test_sharing(client):
    ref = prepared(client)
    assert allocate(client, ref).is_success
    path = base + "customer/shipments/" + ref
    code = client.get(path).json()["code"]
    assert len(code) == 6 and code.isdigit()

    def track():
        token = lookup(client, code)["challenge"]
        otp = inbox(client)[0]["otp"]
        assert len(otp) == 4 and otp.isdigit()
        result = lookup(client, code, challenge=token, otp=otp)
        assert "phase" not in lookup(client, code, challenge=token, otp=otp)
        return result

    assert track()["phase"] == "Shipment planned"

    def event(action):
        assert client.post(
            base + "custody", json=dict(shipment=1, event=action)
        ).is_success

    event("Approve")
    login(client, "TO")
    event("Dispatch")
    engine = client.app.state.engine
    with engine.begin() as c:
        ingest(
            c,
            Reading(
                sensor_id="Van", message_id="hot", temperature_c=10, observed_at=now(c)
            ),
            "simulated",
        )
    journey = client.get(base + "journey/" + code).json()
    assert (
        journey["supervisor"] == "FM"
        and journey["caretaker"] == "officer"
        and journey["samples"][0]["temp"] == 10
    )
    assert track()["phase"] == "Handling review in progress"
    login(client, "receiver")
    event("Receive")
    engine.dispose()
    assert set(track()) == {"phase", "at", "simulation"}
    assert track()["phase"] == "Received"
    private = client.get(path).json()
    assert len(private["history"]) == 1 and private["history"][0]["temp"] == 10
    assert len(private["milestones"]) == 4


def lookup(client, code, **data):
    return client.post(base + "public/track", json=dict(code=code, **data)).json()


def inbox(client):
    return client.get(base + "customer/requests").json()["challenges"]


def test_owner_only(client):
    ref = prepared(client)
    assert allocate(client, ref).is_success
    path = base + "customer/shipments/" + ref
    code = client.get(path).json()["code"]
    assert set(lookup(client, "000000")) == {"challenge"}
    assert not inbox(client)
    challenge = lookup(client, code)["challenge"]
    item = inbox(client)[0]
    assert client.delete(path + "/otp/" + str(item["id"])).is_success
    assert "phase" not in lookup(client, code, challenge=challenge, otp=item["otp"])
    challenge = lookup(client, code)["challenge"]
    otp = inbox(client)[0]["otp"]
    assert "phase" not in lookup(client, "000000", challenge=challenge, otp=otp)
    with client.app.state.engine.begin() as c:
        sql(
            c,
            "INSERT INTO customers SELECT 'peer',org,hash,1 FROM customers WHERE login='acme'",
        )
    assert client.post(
        base + "customer/sessions", json=dict(login="peer", password="test-account-123")
    ).is_success
    assert not inbox(client)
    assert client.get(path).status_code == 404
    assert ref not in client.get(base + "customer/requests").text
    assert client.post(
        base + "customer/sessions", json=dict(login="acme", password="test-account-123")
    ).is_success
    for _ in range(3):
        assert "phase" not in lookup(client, code, challenge=challenge, otp="0000")
    assert not inbox(client)
    assert "phase" not in lookup(client, code, challenge=challenge, otp=otp)
    challenge = lookup(client, code)["challenge"]
    otp = inbox(client)[0]["otp"]
    with client.app.state.engine.begin() as c:
        sql(c, "UPDATE tracking_challenges SET expires=0")
    assert "phase" not in lookup(client, code, challenge=challenge, otp=otp)
    assert not inbox(client)


def test_escalation(client, monkeypatch):
    from vaxguard.watch import escalate

    ref = prepared(client)
    assert allocate(client, ref).is_success
    for event, user in [("Approve", "FM"), ("Dispatch", "TO")]:
        login(client, user)
        assert client.post(
            base + "custody", json=dict(shipment=1, event=event)
        ).is_success
    engine = client.app.state.engine
    with engine.begin() as c:
        t = now(c)
        for i in range(2):
            ingest(
                c,
                Reading(
                    sensor_id="Van",
                    message_id="hot" + str(i),
                    temperature_c=10,
                    observed_at=t + i,
                ),
                "simulated",
            )
    assert client.post(
        base + "watches/1", json=dict(note="Checked", acknowledge=True)
    ).is_success
    engine.dispose()
    with engine.begin() as c:
        escalate(c, t + 299)
        assert sql(c, "SELECT count(*) FROM journal").scalar() == 3
        escalate(c, t + 300)
        escalate(c, t + 301)
    w = client.get(base + "watches").json()["items"][0]
    assert len(w["events"]) == 4 and w["escalated"] == t + 300

    from vaxguard import telegram

    sent = []
    monkeypatch.setattr(
        telegram,
        "send",
        lambda token, chat, message: sent.append((chat, message)) or True,
    )
    for _ in range(5):
        telegram.deliver(engine, "test", {"FM": 1, "TO": 2, "officer": 3})
    assert [x[0] for x in sent] == [2, 3, 1]
    assert "SIMULATED" in sent[0][1]


import pytest


@pytest.mark.parametrize(
    "normal,ack,expected",
    [
        (True, True, False),
        (True, False, True),
        (False, False, True),
        (False, True, True),
    ],
)
def test_deadline_table(client, normal, ack, expected):
    from vaxguard.watch import check, escalate
    from vaxguard.auth import rows

    ref = prepared(client)
    assert allocate(client, ref).is_success
    with client.app.state.engine.begin() as c:
        s = rows(c, "SELECT * FROM shipments")[0]
        check(c, s, "Temperature excursion", True, 100, 10)
        if ack:
            sql(c, "UPDATE watches SET ack=110")
        if normal:
            check(c, s, "Temperature excursion", False, 121, 5)
        escalate(c, 400)
        escalate(c, 410)
        assert sql(c, "SELECT count(*) FROM journal WHERE actor='FM'").scalar() == int(
            expected
        )
        check(c, s, "Monitoring failure", True, 420, None)
        assert sql(c, "SELECT count(*) FROM watches").scalar() == 2


def test_private_pairing(monkeypatch):
    from vaxguard import connect
    import io
    import json

    monkeypatch.setattr(connect.secrets, "token_urlsafe", lambda size: "nonce")

    def reply(url, timeout):
        result = (
            {"username": "VaxGuardBot"}
            if url.endswith("getMe")
            else [
                {
                    "update_id": 1,
                    "message": {
                        "text": "/start nonce",
                        "chat": {"type": "group", "id": 1},
                    },
                },
                {
                    "update_id": 2,
                    "message": {
                        "text": "/start wrong",
                        "chat": {"type": "private", "id": 2},
                    },
                },
                {
                    "update_id": 3,
                    "message": {
                        "text": "/start nonce",
                        "chat": {"type": "private", "id": 3},
                    },
                },
            ]
        )
        return io.BytesIO(json.dumps(dict(result=result)).encode())

    monkeypatch.setattr(connect, "urlopen", reply)
    monkeypatch.setattr(connect, "send", lambda token, chat, text: chat == 3)
    assert connect.pair("fake", ["driver"]) == {"driver": 3}
