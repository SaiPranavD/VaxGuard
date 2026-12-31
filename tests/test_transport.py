from test_stock import login, stock

from vaxguard.telemetry import Reading, ingest, now, sql


def test_transfer(client):
    stock(client)
    engine = client.app.state.engine
    with engine.begin() as c:
        sql(c, "INSERT INTO sites VALUES('West','R','Village',1,3,'24h')")
        sql(
            c,
            "INSERT INTO users SELECT 'receiver',hash,'FM','West',1 FROM users WHERE login='FM'",
        )
        for unit, site in [("B", "West"), ("Van", "East")]:
            sql(
                c,
                "INSERT INTO units VALUES(?,?,?,'disabled','officer',6,2,8,?)",
                unit,
                site,
                unit,
                unit == "Van",
            )
            ingest(
                c,
                Reading(
                    sensor_id=unit, message_id="ok", observed_at=now(c), temperature_c=5
                ),
                "simulated",
            )
    plan = lambda n: client.post(
        "/api/v1/shipments",
        json=dict(slice=1, destination="B", vehicle="Van", carrier="TO", quantity=n),
    )
    assert plan(7).status_code == 409
    assert plan(5).is_success
    event = lambda a: client.post("/api/v1/custody", json=dict(shipment=1, event=a))
    assert event("Dispatch").status_code == 403
    assert event("Approve").is_success
    login(client, "TO")
    assert event("Dispatch").is_success
    with engine.begin() as c:
        ingest(
            c,
            Reading(
                sensor_id="Van",
                message_id="fault",
                observed_at=now(c),
                temperature_c=10,
            ),
            "simulated",
        )
    login(client, "receiver")
    assert event("Receive").is_success
    assert event("Receive").status_code == 409
    with engine.connect() as c:
        assert sql(c, "SELECT unit,qty,status FROM stock ORDER BY id").fetchall() == [
            ("A", 5, "Available"),
            ("B", 5, "Hold"),
        ]
