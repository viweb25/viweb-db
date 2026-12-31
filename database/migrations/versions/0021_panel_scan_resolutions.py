"""Keep an append-only history of engineer decisions on REVIEW results.

The automated result in panel_scans is never changed by a manual decision.
"""
from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE panel_scan_resolutions (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            org_id uuid NOT NULL,
            panel_id uuid NOT NULL,
            scan_id uuid NOT NULL REFERENCES panel_scans(id),
            zone_id uuid NOT NULL,
            component_id uuid,
            original_status text NOT NULL CHECK (original_status = 'REVIEW'),
            original_result jsonb NOT NULL CHECK (jsonb_typeof(original_result) = 'object'),
            disposition text NOT NULL CHECK (disposition IN ('PASS','FAIL')),
            reason text NOT NULL
                CHECK (length(reason) <= 1000 AND length(btrim(reason)) >= 3),
            final_decision text NOT NULL CHECK (final_decision IN ('PASS','FAIL','REVIEW')),
            reviewer_id uuid NOT NULL REFERENCES identity.users(id),
            reviewer_name text NOT NULL,
            reviewer_role text NOT NULL CHECK (reviewer_role IN ('owner','admin')),
            created_at timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY (org_id, panel_id) REFERENCES panel_templates(org_id, id)
        )
    """)
    op.execute("CREATE INDEX panel_scan_resolution_history ON panel_scan_resolutions(scan_id, id)")
    op.execute("""
        CREATE FUNCTION panel_scan_resolutions_append_only() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'panel_scan_resolutions is append-only';
        END $$
    """)
    op.execute("""
        CREATE TRIGGER append_only BEFORE UPDATE OR DELETE OR TRUNCATE
        ON panel_scan_resolutions
        FOR EACH STATEMENT EXECUTE FUNCTION panel_scan_resolutions_append_only()
    """)


def downgrade():
    op.drop_table("panel_scan_resolutions")
    op.execute("DROP FUNCTION panel_scan_resolutions_append_only()")
