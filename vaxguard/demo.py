from .api import create_app
from .storage import ROOT, migrate
from .admin import bootstrap
from .auth import sql, hasher

path=ROOT/"data"/"demo.sqlite"
migrate(path)
app=create_app(path,demo=True,background=True)


def seed():
    engine=app.state.engine
    with engine.connect() as c:
        if sql(c,"SELECT count(*) FROM users").scalar():
            return
    bootstrap(engine,"Training-only-01")
    with engine.begin() as c:
        for site,kind in [("East","Hospital"),("West","Village")]:
            sql(c,"INSERT INTO sites VALUES(?,?,?,?,?,?)",site,"District",kind,17,78 if site=="East" else 78.1,"24h")
            for role in ["FM","CO","QC","MT","TO"]:
                sql(c,"INSERT INTO users VALUES(?,?,?,?,1)",role+site,hasher.hash("Training-only-01"),role,site)
        for unit,site in [("A","East"),("B","West"),("Van","East")]:
            sql(c,"INSERT INTO units VALUES(?,?,?,?,?,?,?,?,?)",unit,site,"S"+unit,"disabled","CO"+site,500,2,8,unit=="Van")


seed()
