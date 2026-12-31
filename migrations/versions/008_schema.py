from alembic import op

revision = "008"
down_revision = "007"


def upgrade():
    op.execute("""CREATE TABLE shipments(id INTEGER PRIMARY KEY,slice INTEGER REFERENCES stock,origin TEXT REFERENCES units,destination TEXT REFERENCES units,vehicle TEXT REFERENCES units,carrier TEXT REFERENCES users,state TEXT,approved TEXT,cosigned TEXT,created INTEGER)""")
    op.execute("""CREATE UNIQUE INDEX active_slice ON shipments(slice) WHERE state!='Received'""")
    op.execute("""CREATE UNIQUE INDEX reserved_vehicle ON shipments(vehicle) WHERE state!='Received'""")
    op.execute("""CREATE TABLE custody(shipment INTEGER REFERENCES shipments,at INTEGER,actor TEXT,event TEXT,UNIQUE(shipment,event))""")
