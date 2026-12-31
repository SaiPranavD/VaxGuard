from alembic import op

revision = "006"
down_revision = "004"


def upgrade():
    op.execute("""CREATE TABLE incidents(id INTEGER PRIMARY KEY,unit TEXT REFERENCES units,reason TEXT,severity TEXT,state TEXT,owner TEXT,opened INTEGER,deadline INTEGER,tech TEXT,review INTEGER DEFAULT 0,closed INTEGER)""")
    op.execute("""CREATE UNIQUE INDEX open_unit ON incidents(unit) WHERE closed IS NULL""")
    op.execute("""CREATE TABLE notices(id INTEGER PRIMARY KEY,incident INTEGER REFERENCES incidents,recipient TEXT,at INTEGER,channel TEXT,body TEXT)""")
    op.execute("""CREATE TABLE actions(incident INTEGER REFERENCES incidents,at INTEGER,actor TEXT,action TEXT,note TEXT)""")
    op.execute("""CREATE TABLE risk(sensor TEXT PRIMARY KEY,since INTEGER,side INTEGER,last INTEGER,started INTEGER)""")
