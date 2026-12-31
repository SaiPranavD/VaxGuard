import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import URL, Connection, Engine, create_engine, event, text

ROOT = Path(__file__).resolve().parents[1]


def config() -> Config:
    cfg = Config()
    cfg.set_main_option("script_location", str(ROOT / "migrations").replace("%", "%%"))
    return cfg


def engine_for(path: Path) -> Engine:
    engine = create_engine(URL.create("sqlite", database=str(path.resolve())))

    @event.listens_for(engine, "connect")
    def configure(db: sqlite3.Connection, _) -> None:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA recursive_triggers=ON")
        db.execute("PRAGMA busy_timeout=5000")

    return engine


def audit(
    conn: Connection,
    actor: str,
    action: str,
    target: str,
    *,
    outcome: str = "success",
    changes: dict | None = None,
    correlation_id: str | None = None,
) -> None:
    # Only allow explicitly reviewed fields into audit payloads.
    safe = {
        k: v
        for k, v in (changes or {}).items()
        if k in {"revision", "status", "role", "capacity"}
        and isinstance(v, (str, int, float))
    }
    conn.execute(
        text("""INSERT INTO audit_event
        (occurred_at,actor,action,target,outcome,correlation_id,changes)
        VALUES (:time,:actor,:action,:target,:outcome,:cid,:changes)"""),
        dict(
            time=datetime.now(UTC).isoformat(),
            actor=actor,
            action=action,
            target=target,
            outcome=outcome,
            cid=correlation_id or uuid4().hex,
            changes=json.dumps(safe, allow_nan=False),
        ),
    )


def migrate(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = engine_for(path)
    try:
        with engine.begin() as conn:
            conn.exec_driver_sql("PRAGMA journal_mode=WAL")
            conn.exec_driver_sql("BEGIN IMMEDIATE")
            cfg = config()
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "head")
            audit(
                conn,
                "system",
                "setup",
                "database",
                changes={
                    "revision": ScriptDirectory.from_config(cfg).get_current_head()
                },
            )
    finally:
        engine.dispose()


def check(db: sqlite3.Connection) -> None:
    head = ScriptDirectory.from_config(config()).get_current_head()
    if (
        db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
        or db.execute("PRAGMA foreign_key_check").fetchone()
        or db.execute("SELECT version_num FROM alembic_version").fetchall() != [(head,)]
    ):
        raise ValueError("Invalid database or revision")
    db.execute("SELECT id, actor, action, target, changes FROM audit_event LIMIT 1")
