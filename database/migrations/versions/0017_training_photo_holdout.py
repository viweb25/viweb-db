"""Keep operator-selected test photos out of model training."""

import sqlalchemy as sa
from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "training_photos", sa.Column("holdout", sa.Boolean(), nullable=False, server_default=sa.false())
    )


def downgrade():
    op.drop_column("training_photos", "holdout")
