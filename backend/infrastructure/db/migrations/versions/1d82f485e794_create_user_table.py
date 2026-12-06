"""create user table

Revision ID: 1d82f485e794
Revises: 
Create Date: 2026-12-06 23:20:17.583413

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from ydb_sqlalchemy.sqlalchemy import types as ydb_types

# revision identifiers, used by Alembic.
revision: str = '1d82f485e794'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'user',
        sa.Column('github_id', ydb_types.UInt64(), autoincrement=False, nullable=False),
        sa.Column('login', sa.String(), nullable=False),
        sa.Column('avatar_url', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('created_at', ydb_types.YqlTimestamp(timezone=True), nullable=False),
        sa.Column('updated_at', ydb_types.YqlTimestamp(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('github_id'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('user')
