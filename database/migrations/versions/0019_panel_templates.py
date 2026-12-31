"""Revisioned workspace panel maps and normalized rectangular zones."""

from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE panel_templates (
            org_id uuid NOT NULL REFERENCES organisations(id),
            id uuid NOT NULL,
            version integer NOT NULL DEFAULT 1 CHECK (version > 0),
            document jsonb NOT NULL CHECK (jsonb_typeof(document->'zones') = 'array'),
            updated_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (org_id, id)
        )
    """)
    op.execute("CREATE INDEX panel_recent ON panel_templates(org_id, updated_at DESC)")


def downgrade():
    op.drop_table("panel_templates")
