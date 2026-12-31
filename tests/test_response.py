from test_registry import register

from vaxguard.incidents import deadlines, policy, rows, sql
from vaxguard.telemetry import Reading, ingest, now


def test_response(client):
    register(client)
    with client.app.state.engine.begin() as c:
        t = now(c)
        for i in range(14):
            ingest(
                c,
                Reading(
                    sensor_id="s1",
                    message_id=str(i),
                    observed_at=t + i * 5,
                    temperature_c=9,
                    power=False,
                ),
                "simulated",
            )
        cases = rows(c, "select * from incidents")
        assert len(cases) == 1 and "Excursion" in cases[0]["reason"]
        deadlines(c, t + 200, policy(c))
        count = sql(c, "select count(*) from notices").scalar()
        deadlines(c, t + 200, policy(c))
        assert sql(c, "select count(*) from notices").scalar() == count
    assert (
        client.get("/api/v1/incidents").json()["Incidents"][0]["state"] == "Escalated"
    )
    ack = dict(incident=1, action="Acknowledge", note="on call")
    assert client.post("/api/v1/actions", json=ack).is_success
    assert client.post("/api/v1/actions", json=ack).status_code == 403
    assert (
        client.post("/api/v1/actions", json=ack | dict(action="Resolve")).status_code
        == 409
    )
