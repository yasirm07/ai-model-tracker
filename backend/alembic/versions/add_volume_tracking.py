"""Add volume tracking for popularity calculation

Revision ID: add_volume_tracking
Revises: 5ba010ac8197
Create Date: 2026-02-09
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = 'add_volume_tracking'
down_revision = '5ba010ac8197'  # Points to timescaledb migration
branch_labels = None
depends_on = None


def upgrade():
    # Add new table to track daily tweet volume metadata
    op.create_table(
        'daily_volume_stats',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('model_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('total_tweets_found', sa.Integer(), nullable=False),  # How many tweets existed
        sa.Column('tweets_sampled', sa.Integer(), nullable=False),      # How many we actually stored
        sa.Column('search_query', sa.String(200), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['model_id'], ['models.id']),
    )
    op.create_index('ix_daily_volume_stats_model_date', 'daily_volume_stats', ['model_id', 'date'], unique=True)


def downgrade():
    op.drop_index('ix_daily_volume_stats_model_date', table_name='daily_volume_stats')
    op.drop_table('daily_volume_stats')
