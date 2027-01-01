from alembic import op

revision = "0014"
down_revision = "0013"


def upgrade():
    op.execute("""CREATE TABLE booking_links(ref TEXT PRIMARY KEY REFERENCES requests,quote TEXT UNIQUE REFERENCES requests,shipment INTEGER UNIQUE REFERENCES shipments)""")
