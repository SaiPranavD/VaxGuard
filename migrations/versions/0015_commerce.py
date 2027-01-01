from alembic import op

revision = "0015"
down_revision = "0014"


def upgrade():
    op.execute("""CREATE TABLE shares(id INTEGER PRIMARY KEY,ref TEXT REFERENCES requests,token TEXT UNIQUE,expires INTEGER,revoked INTEGER DEFAULT 0)""")
    op.execute("""CREATE TABLE milestones(id INTEGER PRIMARY KEY,ref TEXT REFERENCES requests,phase TEXT,at INTEGER,source TEXT UNIQUE)""")
    op.execute("""CREATE INDEX milestone_ref ON milestones(ref,id)""")
    op.execute("""CREATE TABLE evidence(ref TEXT REFERENCES requests,reading INTEGER REFERENCES readings,PRIMARY KEY(ref,reading))""")
    op.execute("""CREATE TABLE tracking_attempts(ip TEXT,at INTEGER)""")
