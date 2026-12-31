import time

from test_registry import register

from vaxguard.telemetry import compact, sql, tick


def test_ingest(client):
    key = register(client)
    data = dict(
        sensor_id="s1", message_id="one", temperature_c=3, observed_at=int(time.time())
    )
    post = lambda: client.post(
        "/api/v1/readings", headers={"x-device-key": key}, json=data
    )
    assert not post().json()["duplicate"]
    assert post().json()["duplicate"]
    data["temperature_c"] = 9
    assert post().status_code == 409
    key = "wrong"
    assert post().status_code == 403
    with client.app.state.engine.begin() as c:
        compact(c, int(time.time()) + 7200)
        assert sql(c, "select n from hourly").scalar() == 1
        assert sql(c, "select count(*) from archive").scalar() == 1


def test_simulation(client):
    register(client)
    run = lambda action, confirmation="none": client.post(
        "/api/v1/simulation",
        json=dict(action=action, scenario="Normal", confirmation=confirmation),
    )
    assert run("Start").status_code == 403
    client.app.state.demo = True
    assert run("Start").is_success
    engine = client.app.state.engine
    tick(engine)
    engine.dispose()
    assert run("Pause").is_success
    tick(engine)
    assert client.get("/api/v1/system").json()["Simulation"][0]["step"] == 1
    assert run("Reset").status_code == 422
    assert run("Reset", "RESET-DEMO").is_success
    assert not client.get("/api/v1/system").json()["Simulation"]
