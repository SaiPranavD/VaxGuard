from concurrent.futures import ThreadPoolExecutor

from test_registry import register

from vaxguard.telemetry import Reading, ingest, now


def login(cl, user):
    assert cl.post(
        "/api/v1/sessions", json=dict(login=user, password="testing-only-123")
    ).is_success


def stock(cl):
    register(cl)
    for role in ["FM", "QC", "TO", "MT"]:
        assert cl.post(
            "/api/v1/users",
            json=dict(login=role, password="testing-only-123", role=role, site="East"),
        ).is_success
    login(cl, "FM")
    batch = dict(
        lot="LOT",
        product="Training",
        manufacturer="Lab",
        made="2020-01-01",
        expiry="2099-01-01",
        unit="A",
        quantity=10,
    )
    assert cl.post("/api/v1/batches", json=batch).is_success


def test_stock(client):
    stock(client)

    def debit(n):
        return client.post(
            "/api/v1/adjustments",
            json=dict(slice=1, delta=-7, reason="count", reference=str(n)),
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(debit, [1, 2])) == [200, 409]
    with client.app.state.engine.begin() as c:
        ingest(
            c,
            Reading(
                sensor_id="s1", message_id="abc", observed_at=now(c), temperature_c=10
            ),
            "simulated",
        )
    view = lambda: client.get("/api/v1/inventory").json()["Stock"][0]
    assert view()["qty"] == 3 and view()["status"] == "Hold"
    login(client, "QC")
    post = lambda decision: client.post(
        "/api/v1/decisions", json=dict(slice=1, evidence="checked", decision=decision)
    )
    assert post("Quarantine").is_success
    assert post("Release").status_code == 409
