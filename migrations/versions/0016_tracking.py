import secrets
from alembic import op

revision = "0016"
down_revision = "0015"


def upgrade():
    op.execute(
        "ALTER TABLE booking_links ADD COLUMN owner TEXT REFERENCES customers(login)"
    )
    op.execute("""UPDATE booking_links SET owner=(
      SELECT c.login FROM commands m JOIN customers c ON m.actor='customer:'||c.login
      JOIN requests r ON r.ref=m.result AND r.org=c.org WHERE m.result=booking_links.ref
    )""")
    op.execute("""CREATE TABLE shipment_codes(
      shipment INTEGER PRIMARY KEY REFERENCES shipments ON DELETE CASCADE,
      code TEXT NOT NULL UNIQUE CHECK(length(code)=6 AND code NOT GLOB '*[^0-9]*'))""")
    db = op.get_bind()
    used = set()
    for shipment in db.exec_driver_sql("SELECT id FROM shipments").scalars().all():
        code = str(100000 + secrets.randbelow(900000))
        while code in used:
            code = str(100000 + secrets.randbelow(900000))
        used.add(code)
        db.exec_driver_sql("INSERT INTO shipment_codes VALUES(?,?)", (shipment, code))
    op.execute("UPDATE shares SET revoked=1")
    op.execute("""CREATE TABLE tracking_challenges(
      id INTEGER PRIMARY KEY AUTOINCREMENT, challenge TEXT NOT NULL UNIQUE, ref TEXT NOT NULL REFERENCES booking_links ON DELETE CASCADE,
      otp TEXT NOT NULL, expires INTEGER NOT NULL, tries INTEGER NOT NULL DEFAULT 0)""")
    op.execute("CREATE INDEX challenge_expiry ON tracking_challenges(expires)")
    op.execute("CREATE INDEX challenge_ref ON tracking_challenges(ref)")
