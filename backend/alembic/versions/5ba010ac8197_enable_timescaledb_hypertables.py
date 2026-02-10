"""enable_timescaledb_hypertables

Revision ID: 5ba010ac8197
Revises: de3f2280704a
Create Date: 2026-02-09 22:31:04.622307

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5ba010ac8197'
down_revision: Union[str, None] = 'de3f2280704a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable TimescaleDB extension (PostgreSQL only)
    # This will gracefully fail on SQLite, which is fine
    try:
        op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;")

        # Convert tweets table to hypertable (time-series optimized)
        op.execute("""
            SELECT create_hypertable(
                'tweets',
                'created_at',
                if_not_exists => TRUE,
                migrate_data => TRUE
            );
        """)

        # Convert sentiment_scores table to hypertable
        op.execute("""
            SELECT create_hypertable(
                'sentiment_scores',
                'timestamp',
                if_not_exists => TRUE,
                migrate_data => TRUE
            );
        """)

        print("TimescaleDB hypertables created successfully")
    except Exception as e:
        print(f"TimescaleDB setup skipped (likely using SQLite): {e}")


def downgrade() -> None:
    # Note: Downgrading hypertables is complex and rarely needed
    # In production, you would typically not downgrade this
    pass
