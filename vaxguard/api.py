import sqlite3
from contextlib import closing
from pathlib import Path

from alembic.script import ScriptDirectory
from fastapi import FastAPI, Response

from .storage import ROOT, config


def create_app(database: Path) -> FastAPI:
    app = FastAPI(title="VaxGuard AI", docs_url=None, redoc_url=None, openapi_url=None)
    expected = ScriptDirectory.from_config(config()).get_current_head()

    @app.get("/api/v1/health")
    def health(response: Response) -> dict[str, str]:
        try:
            uri = database.resolve().as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True, timeout=1)) as db:
                if db.execute("SELECT version_num FROM alembic_version").fetchall() == [(expected,)]:
                    db.execute("SELECT id FROM audit_event LIMIT 1")
                    return {"status": "ready"}
        except sqlite3.Error:
            pass
        response.status_code = 503
        return {"status": "unavailable"}

    return app


app = create_app(ROOT / "data" / "local.sqlite")
