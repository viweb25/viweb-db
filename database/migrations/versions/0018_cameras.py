"""Workspace cameras, one-time pairing and bounded latest-frame storage."""

from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE edge_cameras (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            org_id uuid NOT NULL REFERENCES organisations(id),
            owner_id uuid NOT NULL REFERENCES identity.users(id),
            requested_by uuid REFERENCES identity.users(id),
            name text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
            source text NOT NULL CHECK (source IN ('usb', 'rtsp')),
            pair_hash bytea, pair_until timestamptz, device_hash bytea,
            seen_at timestamptz, ready boolean NOT NULL DEFAULT false,
            program_id uuid REFERENCES inspection_programs(id) ON DELETE SET NULL,
            revision integer, interval_s integer NOT NULL DEFAULT 0
                CHECK (interval_s = 0 OR interval_s BETWEEN 10 AND 86400),
            next_due timestamptz,
            ticket uuid, deadline timestamptz, inspect boolean NOT NULL DEFAULT false,
            preview bytea, captured_at timestamptz,
            last_run uuid REFERENCES inspection_runs(id) ON DELETE SET NULL,
            message text, UNIQUE (org_id, name)
        )
    """)


def downgrade():
    op.drop_table("edge_cameras")
