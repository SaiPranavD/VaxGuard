def customer(client, name="acme", org="Acme"):
    credentials = dict(login=name, password="test-account-123")
    assert (
        client.post(
            "/api/v1/employee/memberships", json=credentials | dict(org=org)
        ).status_code
        == 201
    )
    assert client.post("/api/v1/customer/sessions", json=credentials).is_success


def test_customer_sessions(client):
    url = "/api/v1/customer/sessions/current"
    assert client.get(url).status_code == 401
    customer(client)
    assert client.get(url).json()["org"] == "Acme"
    assert client.patch(
        "/api/v1/employee/memberships/acme", json=dict(active=False)
    ).is_success
    assert client.get(url).status_code == 401
    customer(client, "beta", "Beta")
    client.delete("/api/v1/sessions/current")
    assert client.get("/api/v1/users").status_code == 401
    assert client.get(url).json()["org"] == "Beta"
    assert client.delete(url).is_success
    assert client.get(url).status_code == 401
