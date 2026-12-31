from test_registry import register

from vaxguard import analysis
from vaxguard.registry import Policy
from vaxguard.telemetry import Reading, ingest, now, sql


def test_trend():
    p = Policy()
    series = lambda slope: [dict(at=i * 5, temp=4 + slope * i) for i in range(6)]
    assert analysis.forecast(series(0.5), 2, 8, p)["seconds"] == 15
    assert analysis.forecast(series(-0.25), 2, 8, p)["seconds"] == 15
    assert not analysis.forecast(series(0), 2, 8, p)
    gap = series(0.5)
    gap[-1]["at"] = 100
    assert not analysis.forecast(gap, 2, 8, p)


def test_failure(client, monkeypatch):
    register(client)
    monkeypatch.setattr(analysis, "forecast", lambda *args: 1 / 0)
    with client.app.state.engine.begin() as c:
        ingest(
            c,
            Reading(
                sensor_id="s1",
                message_id="a",
                observed_at=now(c),
                temperature_c=9,
                power=False,
            ),
            "simulated",
        )
        assert sql(c, "select severity from incidents").scalar() == "Critical"
        assert sql(c, "select failures from health").scalar() == 1
