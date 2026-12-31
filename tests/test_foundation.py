import sqlite3
from contextlib import closing
from time import monotonic

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from vaxguard.__main__ import snapshot
from vaxguard.api import create_app
from vaxguard.storage import audit, engine_for, migrate


def test_health_and_upgrade(tmp_path):
    path = tmp_path / "facility one.sqlite"
    with TestClient(create_app(path)) as client:
        assert client.get("/api/v1/health").status_code == 503
        assert not path.exists()
        migrate(path)
        migrate(path)
        assert client.get("/api/v1/health").json() == {"status": "ready"}
        with closing(sqlite3.connect(path)) as db:
            assert db.execute("select count(*) from audit_event").fetchone() == (2,)
            db.execute("update alembic_version set version_num='old'")
            db.commit()
        assert client.get("/api/v1/health").status_code == 503


def test_audit_atomicity_and_privacy(tmp_path):
    path = tmp_path / "a.sqlite"
    migrate(path)
    engine = engine_for(path)
    try:
        with pytest.raises(RuntimeError), engine.begin() as conn:
            audit(conn, "test", "rollback", "1")
            raise RuntimeError
        with engine.begin() as conn:
            assert conn.exec_driver_sql("pragma foreign_keys").scalar() == 1
            assert conn.exec_driver_sql("pragma journal_mode").scalar() == "wal"
            assert (
                conn.exec_driver_sql("select count(*) from audit_event").scalar() == 1
            )
            audit(
                conn, "admin", "edit", "1", changes={"password": "secret", "role": "QC"}
            )
            assert (
                conn.exec_driver_sql(
                    "select changes from audit_event where target='1'"
                ).scalar()
                == '{"role": "QC"}'
            )
        for sql in ["delete from audit_event", "update audit_event set target='2'"]:
            with pytest.raises(IntegrityError), engine.begin() as conn:
                conn.exec_driver_sql(sql)
    finally:
        engine.dispose()


def test_online_backup_and_isolated_restore(tmp_path):
    path, backup, copy = [
        tmp_path / f"{name}.sqlite" for name in ("source", "backup", "copy")
    ]
    migrate(path)
    with closing(sqlite3.connect(path)) as db:
        db.execute("begin immediate")
        db.execute("create table uncommitted(id integer)")
        # A writer must finish before the backup completion audit can commit.
        db.rollback()
        digest = snapshot(path, backup)
        with pytest.raises(FileExistsError):
            snapshot(backup, path, restore=True)
        start = monotonic()
        assert snapshot(backup, copy, restore=True) == digest
        assert monotonic() - start < 600
        assert db.execute("select action from audit_event order by id").fetchall() == [
            ("setup",),
            ("backup",),
        ]
    with closing(sqlite3.connect(copy)) as db:
        assert db.execute("select action from audit_event order by id").fetchall() == [
            ("setup",),
            ("restore",),
        ]
    backup.write_bytes(b"damaged")
    with pytest.raises(ValueError, match="Checksum"):
        snapshot(backup, tmp_path / "invalid.sqlite", restore=True)
    assert not (tmp_path / "invalid.sqlite").exists()
