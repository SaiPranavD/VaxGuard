from alembic import op

revision = "007"
down_revision = "006"


def upgrade():
    op.execute("""CREATE TABLE lots(lot TEXT PRIMARY KEY,product TEXT,manufacturer TEXT,made TEXT,expiry TEXT,low REAL,high REAL,CHECK(made<expiry AND low<high))""")
    op.execute("""CREATE TABLE stock(id INTEGER PRIMARY KEY,lot TEXT REFERENCES lots,unit TEXT REFERENCES units,qty INTEGER CHECK(qty>=0),status TEXT,since INTEGER,parent INTEGER REFERENCES stock)""")
    op.execute("""CREATE TABLE movements(id INTEGER PRIMARY KEY,slice INTEGER REFERENCES stock,at INTEGER,delta INTEGER,actor TEXT,note TEXT,command TEXT UNIQUE)""")
    op.execute("""CREATE TABLE exposures(slice INTEGER REFERENCES stock,incident INTEGER REFERENCES incidents,at INTEGER,status TEXT,PRIMARY KEY(slice,incident))""")
    op.execute("""CREATE TABLE decisions(slice INTEGER REFERENCES stock,at INTEGER,actor TEXT,decision TEXT,note TEXT)""")
