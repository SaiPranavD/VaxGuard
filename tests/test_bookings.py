from concurrent.futures import ThreadPoolExecutor
from test_customers import customer
from test_requests import journey, base
from test_stock import stock
from vaxguard.telemetry import sql, ingest, now, Reading


def prepared(client):
    customer(client)
    stock(client)
    with client.app.state.engine.begin() as c:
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
    return client.post(base + "customer/bookings", json=journey()).json()["ref"]


def allocate(client, ref, dest="B"):
    return client.post(
        base + "employee/bookings/" + ref + "/allocate",
        json=dict(slice=1, destination=dest, vehicle="Van", carrier="TO", version=1),
    )


def test_booking(client):
    ref = prepared(client)
    assert allocate(client, ref, "A").status_code == 409
    with ThreadPoolExecutor(2) as pool:
        assert sorted(
            pool.map(lambda _: allocate(client, ref).status_code, [1, 2])
        ) == [200, 409]
    assert (
        client.post(
            base + "customer/bookings/" + ref + "/withdraw", json=dict(version=1)
        ).status_code
        == 409
    )
    with client.app.state.engine.connect() as c:
        assert sql(c, "SELECT count(*) FROM shipments").scalar() == 1
        assert sql(c, "SELECT sum(qty) FROM stock").scalar() == 10


def test_withdraw(client):
    ref = prepared(client)
    assert client.post(
        base + "customer/bookings/" + ref + "/withdraw", json=dict(version=1)
    ).is_success
    assert allocate(client, ref).status_code == 409
