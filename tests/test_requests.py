from test_customers import customer
from test_registry import register
from vaxguard.auth import sql

base = "/api/v1/"


def prepare(cl):
    register(cl)
    with cl.app.state.engine.begin() as c:
        sql(c, "INSERT INTO sites VALUES('West','R','Village',1,3,'24h')")
        sql(
            c,
            "INSERT INTO users SELECT 'fm',hash,'FM','East',1 FROM users WHERE login='admin'",
        )
    assert cl.post(
        base + "sessions", json=dict(login="fm", password="testing-only-123")
    ).is_success


def journey():
    return dict(
        site="East",
        contact="demo@example.org",
        company="Acme",
        key="0123456789aa",
        journey=dict(
            destination="West",
            service="Healthcare logistics",
            packages=2,
            units=5,
            product="Training",
            low=2,
            high=8,
            pickup="2090-01-01T04:00:00Z",
            until="2090-01-02T04:00:00Z",
        ),
    )


def test_guest_quote(client):
    customer(client)
    client.delete(base + "customer/sessions/current")
    prepare(client)
    post = lambda path, **data: client.post(base + path, json=data)
    guest = post("public/quotes", **journey()).json()
    ref = guest["ref"]
    assert post("public/quotes", **journey()).json()["ref"] == ref
    post("customer/sessions", login="acme", password="test-account-123")
    link = lambda: post("customer/claims", ref=ref, secret=guest["claim"])
    assert link().status_code == 404
    assert post(
        "employee/requests/" + ref, version=1, action="Verify", note="Acme"
    ).is_success
    assert link().is_success
    assert link().status_code == 404
    offer = lambda version: post(
        "employee/requests/" + ref,
        action="Offer",
        note="Handling",
        version=version,
        amount=500,
        expires="2089-01-01T00:00:00Z",
    )
    assert offer(3).is_success and offer(4).is_success
    accept = lambda version: post(
        "customer/requests/" + ref, action="Accept", note="Agreed", version=version
    )
    assert accept(4).status_code == 409
    assert accept(5).is_success
    assert accept(6).status_code == 409
    convert = lambda: post("customer/quotes/" + ref + "/book", version=6)
    assert convert().is_success and convert().status_code == 409


def test_case(client):
    customer(client, "other", "Other")
    customer(client)
    prepare(client)
    ref = client.post(
        base + "public/cases",
        json=dict(
            key="1234567890ab",
            site="East",
            company="Acme",
            contact="demo@example.org",
            topic="Delivery",
            description="Arrival",
        ),
    ).json()["ref"]

    def action(a):
        return client.post(
            base + "employee/requests/" + ref,
            json=dict(version=1, action=a, note=a + " note"),
        )

    assert action("Internal").is_success and action("Closed").is_success
    assert "Internal note" not in client.get(base + "customer/requests").text
    reply = lambda: client.post(
        base + "customer/requests/" + ref,
        json=dict(version=2, action="Reply", note="More"),
    )
    assert reply().is_success
    client.post(
        base + "customer/sessions",
        json=dict(login="other", password="test-account-123"),
    )
    assert reply().status_code == 404
    assert ref not in client.get(base + "customer/requests").text


def test_expiry_and_size(client):
    customer(client)
    prepare(client)
    assert client.post(base + "public/quotes", content="x" * 20000).status_code == 413
    body = journey()
    ref = client.post(base + "public/quotes", json=body).json()["ref"]
    assert client.post(
        base + "employee/requests/" + ref,
        json=dict(
            action="Offer",
            note="Test",
            version=1,
            amount=100,
            expires="2089-12-31T15:00:00Z",
        ),
    ).is_success
    with client.app.state.engine.begin() as c:
        sql(c, "UPDATE offers SET expires=1")
    assert (
        client.post(
            base + "customer/requests/" + ref,
            json=dict(action="Accept", note="OK", version=2),
        ).status_code
        == 409
    )
    assert (
        client.get(base + "customer/requests").headers["cache-control"]
        == "private, no-store"
    )
