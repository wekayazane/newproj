"""initial

Revision ID: 0001
Revises: 
Create Date: 2025-10-22
"""
from alembic import op
import sqlalchemy as sa

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('username', sa.String, nullable=False, unique=True),
        sa.Column('hashed_password', sa.String, nullable=False),
        sa.Column('is_active', sa.Boolean, default=True),
    )
    op.create_table(
        'items',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String, nullable=False),
        sa.Column('description', sa.String),
        sa.Column('price', sa.Float, nullable=False),
        sa.Column('quantity', sa.Integer, default=0),
        sa.Column('owner_id', sa.Integer, sa.ForeignKey('users.id')),
    )
    op.create_table(
        'orders',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id')),
        sa.Column('item_id', sa.Integer, sa.ForeignKey('items.id')),
        sa.Column('quantity', sa.Integer, nullable=False),
        sa.Column('total_price', sa.Float, nullable=False),
    )


def downgrade():
    op.drop_table('orders')
    op.drop_table('items')
    op.drop_table('users')
