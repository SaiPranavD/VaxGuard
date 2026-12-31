from test_registry import register

from vaxguard.auth import sql


def test_monitor(client):
    register(client)
    with client.app.state.engine.begin() as c:
        sql(c, "INSERT INTO sites VALUES('Other','R','Hospital',0,0,'24h')")
        sql(c, "INSERT INTO units VALUES('B','Other','s2','x','admin',5,2,8,0)")
    assert len(client.get("/api/v1/monitor").json()["units"]) == 2
    client.post(
        "/api/v1/sessions", json=dict(login="officer", password="testing-only-123")
    )
    units = client.get("/api/v1/monitor").json()["units"]
    assert len(units) == 1 and units[0]["status"] == "Stale"
    for _ in range(2):
        with client.websocket_connect(
            "/api/v1/events", headers={"origin": "http://testserver"}
        ) as ws:
            assert ws.receive_json()["refresh"]
