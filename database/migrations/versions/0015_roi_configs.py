"""ROI Studio: one golden reference photo and its regions of interest per project.

Each region holds a shape (rectangle, rotated rectangle, polygon, circle or the full
image) in 0-1 coordinates of the reference photo, its role (inspect or ignore) and the
rule checked inside it (part present, exact count, or no defect). New photos are aligned
to the reference before the regions are applied.
"""

from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE roi_configs (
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
    op.execute("CREATE INDEX roi_configs_org_idx ON roi_configs (org_id)")


def downgrade():
    op.execute("DROP TABLE roi_configs")
