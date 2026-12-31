from alembic import op

revision = "004"
down_revision = "003"


def upgrade():
    op.execute("""CREATE TABLE readings(id INTEGER PRIMARY KEY, sensor TEXT REFERENCES units(sensor), message TEXT, at INTEGER, received INTEGER, temp REAL, power INTEGER, door INTEGER, battery REAL, humidity REAL, source TEXT, pinned INTEGER DEFAULT 0, UNIQUE(sensor,message))""")
    op.execute("""CREATE INDEX timeline ON readings(sensor,at DESC)""")
    op.execute("""CREATE INDEX lifecycle ON readings(at)""")
    op.execute("""CREATE TABLE clock(id INTEGER PRIMARY KEY, scenario TEXT, speed INTEGER, virtual INTEGER, due REAL, step INTEGER, running INTEGER)""")
    op.execute("""CREATE TABLE hourly(sensor TEXT,hour INTEGER,source TEXT,n INTEGER,minimum REAL,maximum REAL,average REAL,PRIMARY KEY(sensor,hour,source))""")
    op.execute("""CREATE TABLE archive(sensor TEXT,hour INTEGER,source TEXT,payload BLOB,checksum TEXT,PRIMARY KEY(sensor,hour,source))""")
    op.execute("""CREATE TABLE health(id INTEGER PRIMARY KEY, heartbeat REAL, failures INTEGER, error TEXT, compacted INTEGER)""")
    op.execute("""INSERT INTO health VALUES(1,0,0,'',0)""")
