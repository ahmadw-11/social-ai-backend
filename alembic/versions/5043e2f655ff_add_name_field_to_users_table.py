"""Add name field to users table

Revision ID: 5043e2f655ff
Revises: 
Create Date: 2025-07-10 20:32:45.262933
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5043e2f655ff'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Step 1: Add column as nullable
    op.add_column('users', sa.Column('name', sa.String(), nullable=True))

    # Step 2: Backfill existing rows
    op.execute("UPDATE users SET name = 'Unnamed' WHERE name IS NULL")

    # Step 3: Alter column to be non-nullable
    op.alter_column('users', 'name', nullable=False)

    # Drop is_active column as before
    op.drop_column('users', 'is_active')


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column('users', sa.Column('is_active', sa.BOOLEAN(), autoincrement=False, nullable=True))
    op.drop_column('users', 'name')
