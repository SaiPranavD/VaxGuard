import subprocess
import sys

from test_registry import register

from vaxguard.storage import engine_for, migrate
from vaxguard.telemetry import Reading, ingest, now, sql


def test_crash_recovery(tmp_path):
    path = tmp_path / "crash.sqlite"
    migrate(path)
    code = """import sqlite3, sys, os
c=sqlite3.connect(sys.argv[1])
c.execute("INSERT INTO sites VALUES('central','A','Clinic',0,0,'24h')")
c.commit()
c.execute("UPDATE sites SET kind='Village'")
os._exit(7)
"""
    assert subprocess.run([sys.executable, "-c", code, str(path)]).returncode == 7
    engine = engine_for(path)
    with engine.connect() as c:
        assert sql(c, "PRAGMA integrity_check").scalar() == "ok"
        assert sql(c, "SELECT kind FROM sites").scalar() == "Clinic"
    engine.dispose()


def test_freeze_gap_invalid_late(client):
    register(client)
    with client.app.state.engine.begin() as c:
        t = now(c)
        for n, value in [(0, 2), (1, 8), (2, -1), (80, 1), (85, 1), (30, 15)]:
            ingest(
                c,
                Reading(
                    sensor_id="s1",
                    message_id=str(n),
                    observed_at=t + n,
                    temperature_c=value,
                ),
                "simulated",
            )
        assert sql(c, "SELECT last FROM risk").scalar() == t + 85
        reasons = sql(c, "SELECT reason FROM incidents").scalar()
        assert "Late evidence" in reasons and "Excursion" not in reasons
    assert (
        client.post(
            "/api/v1/readings",
            headers={"x-device-key": "bad"},
            json={"sensor_id": "s1"},
        ).status_code
        == 422
    )


def test_change_limits(client):
    register(client)
    post = lambda **k: client.post(
        "/api/v1/limits", json=dict(unit="A", capacity=100, low=2, **k)
    )
    assert post(high=1).status_code == 422
    assert post(high=7).is_success
    assert post(high=8).status_code == 409
