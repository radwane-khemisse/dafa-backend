"""remove pack catalog tables

Revision ID: 202606210010
Revises: 202605210009
Create Date: 2026-06-21 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "202606210010"
down_revision: Union[str, None] = "202605210009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DELETE FROM catalog_market_visibility WHERE item_type = 'pack'")
    op.execute("DELETE FROM catalog_visibility WHERE item_type = 'pack'")
    op.drop_table("pack_market_details")
    op.drop_table("pack_market_prices")


def downgrade() -> None:
    op.create_table(
        "pack_market_prices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("pack_id", sa.String(length=80), nullable=False),
        sa.Column("market_code", sa.String(length=10), nullable=False),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("pack_id", "market_code", name="uq_pack_market_price"),
    )
    op.create_index("ix_pack_market_prices_pack_id", "pack_market_prices", ["pack_id"])
    op.create_index("ix_pack_market_prices_market_code", "pack_market_prices", ["market_code"])
    op.create_table(
        "pack_market_details",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("pack_id", sa.String(length=80), nullable=False),
        sa.Column("market_code", sa.String(length=10), nullable=False),
        sa.Column("sku", sa.String(length=120), nullable=False),
        sa.Column("cost", sa.Float(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("pack_id", "market_code", name="uq_pack_market_detail"),
    )
    op.create_index("ix_pack_market_details_pack_id", "pack_market_details", ["pack_id"])
    op.create_index("ix_pack_market_details_market_code", "pack_market_details", ["market_code"])
