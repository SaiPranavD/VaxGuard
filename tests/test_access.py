import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from vaxguard.auth import permit, sql

base = "/api/v1/"


def test_roles(client):
    for role in ["SA", "FM", "CO", "TO", "QC", "MT"]:
        creds = dict(login=role, password="testing-only-123")
        grant = dict(role=role, site="east")
        assert client.post(base + "users", json=creds | grant).status_code == 201
        with TestClient(client.app, headers={"X-VaxGuard": "1"}) as other:
            assert other.get(base + "users").status_code == 401
            assert other.post(base + "sessions", json=creds).is_success
            assert other.get(base + "users").status_code == (
                200 if role == "SA" else 403
            )
            if role != "SA":
                with pytest.raises(HTTPException):
                    permit(grant, role, "west")
            assert client.patch(
                base + "users/" + role, json=grant | dict(active=False)
            ).is_success
            assert other.get(base + "sessions/current").status_code == 401
            assert other.post(base + "sessions", json=creds).status_code == 401


def test_sessions(client):
    assert (
        client.delete(
            base + "sessions/current", headers={"origin": "https://other.invalid"}
        ).status_code
        == 403
    )
    assert client.delete(base + "sessions/current").is_success
    assert client.get(base + "sessions/current").status_code == 401
    assert client.post(
        base + "sessions", json=dict(login="admin", password="testing-only-123")
    ).is_success
    with client.app.state.engine.begin() as c:
        assert sql(c, "select hash from users").scalar().startswith("$argon2id")
        sql(c, "update sessions set expires=0")
    assert client.get(base + "sessions/current").status_code == 401
