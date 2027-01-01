from test_bookings import prepared, allocate
from test_stock import login
from test_requests import base
from vaxguard.telemetry import Reading, ingest, now, sql


def test_sharing(client):
    ref = prepared(client)
    assert allocate(client, ref).is_success
    path = base + "customer/shipments/" + ref
    key = client.post(path + "/shares").json()

    def track(code):
        return client.post(base + "public/track", json=dict(code=code)).json()

    assert track(key["code"])["phase"] == "Shipment planned"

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
    assert track(key["code"])["phase"] == "Handling review in progress"
    login(client, "receiver")
    event("Receive")
    engine.dispose()
    assert set(track(key["code"])) == {"phase", "at", "simulation"}
    assert track(key["code"])["phase"] == "Received"
    private = client.get(path).json()
    assert len(private["history"]) == 1 and private["history"][0]["temp"] == 10
    assert len(private["milestones"]) == 4
    assert client.delete(path + "/shares/" + str(key["id"])).is_success
    invalid = track("invalid")
    assert track(key["code"]) == invalid
    expired = client.post(path + "/shares").json()
    with engine.begin() as c:
        sql(c, "UPDATE shares SET expires=0")
        sql(
            c,
            "INSERT INTO customers SELECT 'guest','Acme',hash,1 FROM customers WHERE login='acme'",
        )
        sql(c, "INSERT INTO organizations VALUES('New')")
        sql(c, "UPDATE customers SET org='New' WHERE login='guest'")
    assert track(expired["code"]) == invalid
    login_path = base + "customer/sessions"
    client.post(login_path, json=dict(login="guest", password="test-account-123"))
    assert client.get(path).status_code == 404
