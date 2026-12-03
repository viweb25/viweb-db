"""Store the production and camera context for training datasets."""

from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE training_datasets
        ADD COLUMN capture_context jsonb NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(capture_context) = 'object')
    """)


def downgrade():
    op.drop_column("training_datasets", "capture_context")
