"""Record the model used to generate each resolution-note embedding."""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "002_embedding_model"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("resolution_notes", sa.Column("embedding_model", sa.String(length=128), nullable=True))


def downgrade() -> None:
    op.drop_column("resolution_notes", "embedding_model")
