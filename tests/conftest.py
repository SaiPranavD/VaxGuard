import pytest
from fastapi.testclient import TestClient

from vaxguard.admin import bootstrap
from vaxguard.api import create_app
from vaxguard.storage import migrate


@pytest.fixture
def client(tmp_path):
    path = tmp_path / "test.sqlite"
    migrate(path)
    app = create_app(path)
    bootstrap(app.state.engine, "testing-only-123")
    with TestClient(app, headers={"X-VaxGuard": "1"}) as cl:
        assert cl.post(
            "/api/v1/sessions", json=dict(login="admin", password="testing-only-123")
        ).is_success
        yield cl
    app.state.engine.dispose()
