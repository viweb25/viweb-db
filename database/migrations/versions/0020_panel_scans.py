"""Save each serial-numbered inspection against its own template snapshot."""
from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE panel_scans (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            org_id uuid NOT NULL,
            panel_id uuid NOT NULL,
            serial text NOT NULL CHECK(length(serial) BETWEEN 1 AND 100),
            template jsonb NOT NULL,
            results jsonb NOT NULL DEFAULT '{}'::jsonb,
            started_at timestamptz NOT NULL DEFAULT now(),
            finished_at timestamptz,
            decision text CHECK(decision IN ('PASS','FAIL','REVIEW')),
            FOREIGN KEY (org_id,panel_id) REFERENCES panel_templates(org_id,id),
            CHECK ((decision IS NULL) = (finished_at IS NULL))
        )
    """)
    op.execute("CREATE INDEX scan_history ON panel_scans(org_id,panel_id,started_at DESC)")


def downgrade():
    op.drop_table("panel_scans")
