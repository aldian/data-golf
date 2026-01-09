"""Increase prediction_type length to 50

Revision ID: 88795d1a751e
Revises: c7df84573c39
Create Date: 2026-01-08 22:00:23.664706

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '88795d1a751e'
down_revision: Union[str, Sequence[str], None] = 'c7df84573c39'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column('predictions', 'prediction_type',
               existing_type=sa.VARCHAR(length=20),
               type_=sa.String(length=50),
               existing_nullable=False)
    
    # Manually drop and recreate the CheckConstraint
    op.execute("ALTER TABLE predictions DROP CONSTRAINT IF EXISTS ck_prediction_type")
    op.execute("ALTER TABLE predictions ADD CONSTRAINT ck_prediction_type CHECK (prediction_type IN ('pre_tournament', 'live', 'pre_tournament_baseline', 'pre_tournament_baseline_history_fit'))")
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    # Manually drop and restore old CheckConstraint
    op.execute("ALTER TABLE predictions DROP CONSTRAINT IF EXISTS ck_prediction_type")
    op.execute("ALTER TABLE predictions ADD CONSTRAINT ck_prediction_type CHECK (prediction_type IN ('pre_tournament', 'live'))")

    op.alter_column('predictions', 'prediction_type',
               existing_type=sa.String(length=50),
               type_=sa.VARCHAR(length=20),
               existing_nullable=False)
    # ### end Alembic commands ###
