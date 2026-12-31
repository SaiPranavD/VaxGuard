"""Record significant operations in the same transaction as domain writes."""
from alembic import op
import sqlalchemy as sa

revision = "001_audit"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "audit_event",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("occurred_at", sa.Text, nullable=False),
        sa.Column("actor", sa.Text, nullable=False),
        sa.Column("action", sa.Text, nullable=False),
        sa.Column("target", sa.Text, nullable=False),
        sa.Column("outcome", sa.Text, nullable=False),
        sa.Column("correlation_id", sa.Text, nullable=False),
        sa.Column("changes", sa.JSON, nullable=False),
        sa.CheckConstraint("outcome IN ('success','failure')"),
    )
    op.create_index("ix_audit_target_time", "audit_event", ["target", "occurred_at"])
    for verb in ("UPDATE", "DELETE"):
        op.execute(f"""CREATE TRIGGER audit_no_{verb} BEFORE {verb} ON audit_event
                       BEGIN SELECT RAISE(ABORT, 'append only'); END""")
