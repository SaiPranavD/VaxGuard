def register(cl):
    def post(path, **fields):
        return cl.post("/api/v1/" + path, json=fields)

    assert post(
        "users", login="officer", password="testing-only-123", role="CO", site="East"
    ).is_success
    assert post(
        "facilities", site="East", kind="Hospital", region="A", lat=1, lon=2
    ).is_success
    return post(
        "equipment", unit="A", site="East", sensor="s1", capacity=100, officer="officer"
    ).json()["key"]


def test_registry(client):
    key = register(client)
    assert key not in client.get("/api/v1/registry").text
    assert (
        client.post(
            "/api/v1/equipment",
            json=dict(
                unit="B", site="East", sensor="s1", capacity=1, officer="officer"
            ),
        ).status_code
        == 409
    )
    assert client.post("/api/v1/settings", json={"interval_s": 60}).status_code == 422
    assert client.post("/api/v1/settings", json={}).is_success
    assert client.post("/api/v1/settings", json={}).status_code == 409
    client.post(
        "/api/v1/sessions", json=dict(login="officer", password="testing-only-123")
    )
    assert client.post("/api/v1/settings", json={}).status_code == 403
    assert len(client.get("/api/v1/registry").json()["Equipment"]) == 1
