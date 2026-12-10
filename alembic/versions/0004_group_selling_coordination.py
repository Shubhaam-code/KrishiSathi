"""group selling members, communication, and notifications

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-10

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0004"
down_revision: Union[str, Sequence[str], None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "group_listing_members",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("listing_id", sa.Integer(), nullable=False),
        sa.Column("farmer_id", sa.Integer(), nullable=False),
        sa.Column("quantity_quintals", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["listing_id"], ["group_listings.id"], name="fk_group_listing_members_listing_id_group_listings", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["farmer_id"], ["users.id"], name="fk_group_listing_members_farmer_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_group_listing_members"),
        sa.UniqueConstraint("listing_id", "farmer_id", name="uq_group_member_listing_farmer"),
    )
    op.create_index("ix_group_listing_members_listing_id", "group_listing_members", ["listing_id"], unique=False)
    op.create_index("ix_group_listing_members_farmer_id", "group_listing_members", ["farmer_id"], unique=False)
    # Preserve legacy group totals by treating the creator as the original contributor.
    op.execute(
        """INSERT INTO group_listing_members
           (listing_id, farmer_id, quantity_quintals, created_at, updated_at)
           SELECT id, creator_id, quantity_quintals, created_at, updated_at
           FROM group_listings"""
    )

    op.create_table(
        "group_messages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("listing_id", sa.Integer(), nullable=False),
        sa.Column("sender_id", sa.Integer(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["listing_id"], ["group_listings.id"], name="fk_group_messages_listing_id_group_listings", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["sender_id"], ["users.id"], name="fk_group_messages_sender_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_group_messages"),
    )
    op.create_index("ix_group_messages_listing_id", "group_messages", ["listing_id"], unique=False)
    op.create_index("ix_group_messages_sender_id", "group_messages", ["sender_id"], unique=False)

    op.create_table(
        "group_notifications",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("listing_id", sa.Integer(), nullable=False),
        sa.Column("recipient_id", sa.Integer(), nullable=False),
        sa.Column("message", sa.String(length=300), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["listing_id"], ["group_listings.id"], name="fk_group_notifications_listing_id_group_listings", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["recipient_id"], ["users.id"], name="fk_group_notifications_recipient_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_group_notifications"),
    )
    op.create_index("ix_group_notifications_listing_id", "group_notifications", ["listing_id"], unique=False)
    op.create_index("ix_group_notifications_recipient_id", "group_notifications", ["recipient_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_group_notifications_recipient_id", table_name="group_notifications")
    op.drop_index("ix_group_notifications_listing_id", table_name="group_notifications")
    op.drop_table("group_notifications")
    op.drop_index("ix_group_messages_sender_id", table_name="group_messages")
    op.drop_index("ix_group_messages_listing_id", table_name="group_messages")
    op.drop_table("group_messages")
    op.drop_index("ix_group_listing_members_farmer_id", table_name="group_listing_members")
    op.drop_index("ix_group_listing_members_listing_id", table_name="group_listing_members")
    op.drop_table("group_listing_members")
