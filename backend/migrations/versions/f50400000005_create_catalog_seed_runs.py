"""Track initial catalog seed runs."""

import sqlalchemy as sa
from alembic import op


revision = "f50400000005"
down_revision = "e40400000004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "catalog_seed_runs",
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("name"),
        mysql_engine="InnoDB",
        mysql_charset="utf8mb4",
    )


def downgrade() -> None:
    runs = sa.table("catalog_seed_runs", sa.column("name"))
    if op.get_bind().scalar(sa.select(runs.c.name).limit(1)) is not None:
        raise RuntimeError("La reversión requiere preservar el registro del seed de catálogo.")
    op.drop_table("catalog_seed_runs")
