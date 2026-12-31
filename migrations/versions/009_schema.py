from alembic import op

revision = "009"
down_revision = "008"


def upgrade():
    op.execute("""CREATE TABLE predictions(sensor TEXT PRIMARY KEY, at INTEGER,seconds INTEGER,rate REAL,spread REAL)""")
