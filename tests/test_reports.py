from test_registry import register

from vaxguard.reports import safe
from vaxguard.telemetry import tick


def test_reports(client):
    register(client)
    client.app.state.demo = True
    upload = lambda body: client.post("/api/v1/imports", content=body)
    assert upload("bad").status_code == 422
    header = "sensor_id,message_id,observed_at,temperature_c\n"
    row = "s1,m,1700000000,5\n"
    assert upload(header + row + row).json()["errors"] == [3]
    digest = upload(header + row).json()["digest"]
    assert client.post("/api/v1/imports/" + digest + "/60").is_success
    tick(client.app.state.engine)
    for kind in "temperature compliance equipment facility incidents response maintenance expiry excursions stock exposure shipments forecast".split():
        assert client.get("/api/v1/reports?kind=" + kind).is_success
    assert "imported" in client.get("/api/v1/reports?export=true").text
    assert safe(" =1").startswith("'")
