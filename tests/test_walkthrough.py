import time

from vaxguard.auth import sql
from vaxguard.telemetry import tick
from vaxguard.training import seed


def test_full_drill(client):
    engine = client.app.state.engine
    client.app.state.demo = True
    with engine.begin() as c:
        seed(c)

    def post(path, **kwargs):
        r = client.post("/api/v1/" + path, json=kwargs)
        assert r.is_success, (path, r.text)

    def login(name):
        post(
            "sessions",
            login=name,
            password="Training-only-01" if name != "admin" else "testing-only-123",
        )

    def advance(n):
        with engine.begin() as c:
            sql(c, "UPDATE clock SET due=?", time.time() - n * 5 + 0.5)
        for _ in range((n + 19) // 20):
            tick(engine)

    post("simulation", action="Start", scenario="Power loss")
    advance(16)
    assert client.get("/api/v1/monitor").json()["units"][0]["forecast"]
    advance(44)
    engine.dispose()
    tick(engine)
    case = client.get("/api/v1/incidents").json()["Incidents"][0]
    assert case["state"] == "Escalated" and "Excursion" in case["reason"]
    assert (
        client.get(
            "/api/v1/comparison?sensor=SA&first=30&second=120&quantity=50"
        ).json()[1]["dose_minutes"]
        == 100
    )

    def action(name):
        post(
            "actions",
            incident=case["id"],
            action=name,
            note="Checked equipment",
            technician="MTEast",
        )

    login("FMEast")
    for name in ("Acknowledge", "Investigate", "Assign"):
        action(name)
    login("MTEast")
    action("Repair")
    login("QCEast")
    post("decisions", slice=1, decision="Quarantine", evidence="Review pending")
    login("COEast")
    post(
        "shipments",
        slice=1,
        quantity=100,
        destination="B",
        vehicle="Van",
        carrier="TOEast",
    )
    login("FMEast")
    post("custody", shipment=1, event="Approve")
    login("TOEast")
    assert (
        client.post(
            "/api/v1/custody", json=dict(shipment=1, event="Dispatch")
        ).status_code
        == 409
    )
    login("QCEast")
    post("custody", shipment=1, event="Co-sign")
    login("TOEast")
    post("custody", shipment=1, event="Dispatch")
    login("FMWest")
    post("custody", shipment=1, event="Receive")
    assert (
        client.get("/api/v1/passport?lot=TRAIN-01").json()["Stock"][0]["status"]
        == "Quarantine"
    )
    assert b"<svg" in client.get("/api/v1/passport?lot=TRAIN-01&qr=true").content
    login("FMEast")
    assert client.get("/api/v1/passport?lot=TRAIN-01").status_code == 404
    advance(25)
    login("QCEast")
    action("Review")
    login("FMEast")
    action("Resolve")
    login("QCWest")
    post("decisions", slice=1, decision="Release", evidence="Training only")
    login("admin")
    record = client.get("/api/v1/passport?lot=TRAIN-01").json()
    assert len(record["custody"]) == 4 and len(record["decisions"]) == 2
    post("simulation", action="Reset", scenario="Normal", confirmation="RESET-DEMO")
    assert not client.get("/api/v1/incidents").json()["Incidents"]
