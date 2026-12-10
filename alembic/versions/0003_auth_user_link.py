"""link domain accounts to shared SQLite auth identities

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-10

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0003"
down_revision: Union[str, Sequence[str], None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(sa.Column("auth_user_id", sa.String(length=36), nullable=True))
        batch_op.create_index("ix_users_auth_user_id", ["auth_user_id"], unique=True)


def downgrade() -> None:
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_index("ix_users_auth_user_id")
        batch_op.drop_column("auth_user_id")
