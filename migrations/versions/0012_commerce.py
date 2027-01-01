from alembic import op

revision = "0012"
down_revision = "0011"


def upgrade():
    op.execute("""CREATE TABLE organizations(name TEXT PRIMARY KEY)""")
    op.execute("""CREATE TABLE customers(login TEXT PRIMARY KEY,org TEXT NOT NULL REFERENCES organizations,hash TEXT NOT NULL,active INTEGER DEFAULT 1 NOT NULL)""")
    op.execute("""CREATE TABLE customer_sessions(token TEXT PRIMARY KEY,login TEXT REFERENCES customers,expires INTEGER NOT NULL)""")
    op.execute("""CREATE TABLE client_attempts(ip TEXT,at INTEGER)""")
