"""add last_payment_date to subscriptions

Revision ID: cc67cab648e5
Revises: 5ffe00ecb482
Create Date: 2026-11-30 21:33:00.516199

"""
from alembic import op
import sqlalchemy as sa


revision = 'cc67cab648e5'
down_revision = '5ffe00ecb482'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('subscriptions', sa.Column('last_payment_date', sa.Date(), nullable=True))


def downgrade() -> None:
    op.drop_column('subscriptions', 'last_payment_date')
