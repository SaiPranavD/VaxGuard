from alembic import op

revision = "0017"
down_revision = "0016"


def upgrade():
    op.execute(
        "ALTER TABLE shipments ADD COLUMN caretaker TEXT REFERENCES users(login)"
    )
    op.execute(
        "ALTER TABLE shipments ADD COLUMN supervisor TEXT REFERENCES users(login)"
    )
    op.execute("""UPDATE shipments SET caretaker=(SELECT officer FROM units WHERE unit=shipments.vehicle),
        supervisor=(SELECT login FROM users JOIN units USING(site) WHERE unit=origin AND role='FM' AND active=1 ORDER BY login LIMIT 1)""")
    op.execute(
        "CREATE TABLE journey_samples(shipment INTEGER REFERENCES shipments ON DELETE CASCADE,reading INTEGER REFERENCES readings,PRIMARY KEY(shipment,reading))"
    )
    op.execute(
        "INSERT INTO journey_samples SELECT shipment,reading FROM evidence JOIN booking_links USING(ref)"
    )
