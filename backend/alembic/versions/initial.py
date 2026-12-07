"""Create studen table.

Revision ID: initial
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = 'initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'studen',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('gpa', sa.Numeric(precision=18, scale=4), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('studen')
