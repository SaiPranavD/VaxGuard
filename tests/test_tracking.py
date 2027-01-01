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
    journey=client.get(base+"journey/"+code).json()
    assert journey["supervisor"]=="FM" and journey["caretaker"]=="officer" and journey["samples"][0]["temp"]==10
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
