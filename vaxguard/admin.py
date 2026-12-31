from getpass import getpass

from .auth import hasher, sql
from .storage import ROOT, audit, engine_for


def bootstrap(engine, password):
    with engine.begin() as c:
        sql(
            c,
            "INSERT INTO users VALUES('admin',?,'SA','network',1)",
            hasher.hash(password),
        )
        audit(c, "operator", "bootstrap", "admin")


if __name__ == "__main__":
    password = getpass("Initial admin password (12–128 characters): ")
    if not 12 <= len(password) <= 128 or password != getpass("Repeat: "):
        raise SystemExit("Invalid or mismatched password")
    bootstrap(engine_for(ROOT / "data" / "local.sqlite"), password)
