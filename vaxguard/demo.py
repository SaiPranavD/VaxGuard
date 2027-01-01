from .admin import bootstrap
from .api import create_app
from .auth import sql
from .storage import ROOT, migrate

path = ROOT / "data" / "demo.sqlite"
migrate(path)
app = create_app(path, demo=True, background=True)


def seed():
    engine = app.state.engine
    with engine.connect() as c:
        if sql(c, "SELECT count(*) FROM users").scalar():
            return
    bootstrap(engine, "Training-only-01")
    with engine.begin() as c:
        from .training import seed as populate

        populate(c)


seed()
with app.state.engine.begin() as c:
    if not sql(c, "SELECT 1 FROM customers").scalar():
        from .customers import Membership, provision

        provision(
            c,
            Membership(
                login="clinic", org="Training Clinic", password="Training-only-01"
            ),
            "demo",
        )
