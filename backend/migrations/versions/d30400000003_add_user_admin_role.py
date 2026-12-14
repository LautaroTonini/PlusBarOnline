"""Add an administrator role for existing user accounts."""

import sqlalchemy as sa
from alembic import op


revision = "d30400000003"
down_revision = "c20400000002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("is_admin", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("users", "is_admin")
