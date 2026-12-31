from alembic import op

revision = "0011"
down_revision = "0010"


def upgrade():
    op.execute("ALTER TABLE health ADD COLUMN seed INTEGER DEFAULT 42")
    op.execute("""CREATE TABLE unit_history(unit TEXT REFERENCES units,version INTEGER,at INTEGER,actor TEXT,before_json TEXT,after_json TEXT,PRIMARY KEY(unit,version))""")
    op.execute("""CREATE TABLE history_windows(slice INTEGER REFERENCES stock,unit TEXT REFERENCES units,started INTEGER,ended INTEGER)""")
    op.execute("""CREATE INDEX history_unit ON history_windows(unit,started,ended)""")
    op.execute("""CREATE INDEX received_index ON readings(received)""")
    op.execute("""CREATE TABLE forecast_log(sensor TEXT,at INTEGER,eta INTEGER,observed INTEGER,PRIMARY KEY(sensor,at))""")
