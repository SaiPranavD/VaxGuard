from alembic import op

revision = "0010"
down_revision = "009"


def upgrade():
    op.execute("""CREATE TABLE staged(seq INTEGER PRIMARY KEY,digest TEXT,at INTEGER,payload TEXT)""")
