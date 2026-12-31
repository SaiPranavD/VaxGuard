import threading
import time

from test_registry import register

from vaxguard.telemetry import sql, tick, worker


def test_no_browser(client):
    register(client)
    engine = client.app.state.engine
    stop = threading.Event()
    with engine.begin() as c:
        sql(
            c,
            "INSERT INTO clock VALUES(1,'Power loss',60,?,?,0,1)",
            int(time.time()),
            time.time() - 4,
        )
    thread = threading.Thread(target=worker, args=(engine, stop, True))
    thread.start()
    try:
        for _ in range(50):
            time.sleep(0.1)
            with engine.connect() as c:
                if sql(c, "SELECT 1 FROM incidents WHERE state='Escalated'").scalar():
                    break
        else:
            raise AssertionError("No autonomous escalation")
    finally:
        stop.set()
        thread.join()


def test_drills(client):
    register(client)
    client.app.state.demo = True
    engine = client.app.state.engine
    with engine.begin() as c:
        sql(
            c,
            "INSERT INTO units VALUES('Van','East','v','disabled','officer',10,2,8,1)",
        )
    for scenario, reason in [
        ("Normal", None),
        ("Disconnect", "Missing heartbeat"),
        ("Door", "Door open"),
        ("Freeze", "Excursion low"),
        ("Forecast", "Predicted breach"),
        ("Transit", "Excursion high"),
        ("Quarantine", "Excursion high"),
        ("Relocation", "Excursion high"),
        ("Multiple", "Power failure"),
        ("Escalation", "Power failure"),
    ]:
        post = lambda action: client.post(
            "/api/v1/simulation",
            json={"scenario": scenario, "action": action, "confirmation": "RESET-DEMO"},
        )
        assert post("Start").is_success
        with engine.begin() as c:
            sql(c, "UPDATE clock SET due=0")
        for _ in range(3):
            tick(engine, True)
        cases = client.get("/api/v1/incidents").json()["Incidents"]
        if reason:
            assert reason in cases[0]["reason"], scenario
        else:
            assert not cases
        if scenario == "Multiple":
            assert len(cases) == 2
        assert post("Reset").is_success
