from alembic import op

revision = "0018"
down_revision = "0017"


def upgrade():
    op.execute(
        """CREATE TABLE watches(id INTEGER PRIMARY KEY AUTOINCREMENT,shipment INTEGER REFERENCES shipments ON DELETE CASCADE,kind TEXT,opened INTEGER,due INTEGER,temp REAL,ack INTEGER,recovered INTEGER,escalated INTEGER)"""
    )
    op.execute(
        "CREATE UNIQUE INDEX active_watch ON watches(shipment,kind) WHERE recovered IS NULL"
    )
    op.execute(
        """CREATE TABLE journal(id INTEGER PRIMARY KEY AUTOINCREMENT,watch INTEGER REFERENCES watches ON DELETE CASCADE,at INTEGER,actor TEXT,action TEXT,delivery TEXT)"""
    )
