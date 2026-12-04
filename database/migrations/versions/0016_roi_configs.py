"""Store ROI Studio's reference photo and inspection regions per training dataset."""

from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade():
    # The earlier feature branch also used revision 0015, but created roi_configs
    # instead of adding capture_context. Bring databases from either branch forward.
    op.execute("""
        ALTER TABLE training_datasets
        ADD COLUMN IF NOT EXISTS capture_context jsonb NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(capture_context) = 'object')
    """)
    op.execute("""
        CREATE TABLE IF NOT EXISTS roi_configs (
            dataset_id uuid PRIMARY KEY REFERENCES training_datasets(id) ON DELETE CASCADE,
            org_id uuid NOT NULL REFERENCES organisations(id),
            reference_photo_id uuid NOT NULL,
            reference_width integer NOT NULL CHECK (reference_width > 0),
            reference_height integer NOT NULL CHECK (reference_height > 0),
            regions jsonb NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(regions) = 'array'),
            revision integer NOT NULL DEFAULT 1 CHECK (revision > 0),
            updated_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS roi_configs_org_idx ON roi_configs (org_id)")


def downgrade():
    op.drop_table("roi_configs")
