"""create oauth attempt table

Revision ID: 9ea828a5de77
Revises: 1d82f485e794
Create Date: 2026-12-07 10:27:40.316608

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from ydb_sqlalchemy.sqlalchemy import types as ydb_types

# revision identifiers, used by Alembic.
revision: str = '9ea828a5de77'
down_revision: Union[str, Sequence[str], None] = '1d82f485e794'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'oauth_attempt',
        sa.Column('state_hash', sa.String(length=64), nullable=False),
        sa.Column('created_at', ydb_types.YqlTimestamp(timezone=True), nullable=False),
        sa.Column('expires_at', ydb_types.YqlTimestamp(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('state_hash'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('oauth_attempt')
