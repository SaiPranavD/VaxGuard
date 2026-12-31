from alembic import op

revision = "003"
down_revision = "002"


def upgrade():
    op.execute("""CREATE TABLE sites(site TEXT PRIMARY KEY, region TEXT NOT NULL, kind TEXT, lat REAL, lon REAL, hours TEXT)""")
    op.execute("""CREATE TABLE units(unit TEXT PRIMARY KEY, site TEXT REFERENCES sites NOT NULL, sensor TEXT UNIQUE NOT NULL, credential TEXT NOT NULL, officer TEXT REFERENCES users, capacity INTEGER CHECK(capacity>0), low REAL, high REAL, vehicle INTEGER, CHECK(low<high))""")
    op.execute("""CREATE TABLE policies(version INTEGER PRIMARY KEY, data TEXT NOT NULL)""")
