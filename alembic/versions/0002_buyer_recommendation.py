"""buyer recommendation profiles and procurement requirements

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-10

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002"
down_revision: Union[str, Sequence[str], None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "buyer_profiles",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("state", sa.String(length=80), nullable=False),
        sa.Column("district", sa.String(length=80), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("max_distance_km", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_buyer_profiles_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_buyer_profiles"),
    )
    op.create_index("ix_buyer_profiles_user_id", "buyer_profiles", ["user_id"], unique=True)

    op.create_table(
        "buyer_crop_requirements",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("buyer_profile_id", sa.Integer(), nullable=False),
        sa.Column("crop_name", sa.String(length=100), nullable=False),
        sa.Column("variety", sa.String(length=100), nullable=True),
        sa.Column("min_quantity_quintals", sa.Float(), nullable=False),
        sa.Column("max_quantity_quintals", sa.Float(), nullable=False),
        sa.Column("min_price_per_quintal", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["buyer_profile_id"], ["buyer_profiles.id"], name="fk_buyer_crop_requirements_buyer_profile_id_buyer_profiles", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_buyer_crop_requirements"),
        sa.UniqueConstraint("buyer_profile_id", "crop_name", "variety", name="uq_buyer_crop_variety"),
    )
    op.create_index("ix_buyer_crop_requirements_buyer_profile_id", "buyer_crop_requirements", ["buyer_profile_id"], unique=False)
    op.create_index("ix_buyer_crop_requirements_crop_name", "buyer_crop_requirements", ["crop_name"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_buyer_crop_requirements_crop_name", table_name="buyer_crop_requirements")
    op.drop_index("ix_buyer_crop_requirements_buyer_profile_id", table_name="buyer_crop_requirements")
    op.drop_table("buyer_crop_requirements")
    op.drop_index("ix_buyer_profiles_user_id", table_name="buyer_profiles")
    op.drop_table("buyer_profiles")
