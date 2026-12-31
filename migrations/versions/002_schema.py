from alembic import op

revision = "002"
down_revision = "001_audit"


def upgrade():
    op.execute("""CREATE TABLE users(login TEXT PRIMARY KEY, hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('SA','FM','CO','MT','QC','TO')), site TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1)""")
    op.execute("""CREATE TABLE sessions(id TEXT PRIMARY KEY, login TEXT REFERENCES users, expires INTEGER NOT NULL)""")
    op.execute("""CREATE INDEX session_user ON sessions(login)""")
    op.execute("""CREATE TABLE failures(ip TEXT, at INTEGER)""")
