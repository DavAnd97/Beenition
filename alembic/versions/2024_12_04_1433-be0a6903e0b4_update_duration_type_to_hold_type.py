# pyright: reportUnknownVariableType=false,reportAttributeAccessIssue=false,reportUnknownMemberType=false
"""
Update.

Revision ID: be0a6903e0b4
Revises: 308339b37b8b
Create Date: 2024-12-04 14:33:14.809432

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op  # type: ignore

# revision identifiers, used by Alembic.
revision: str = "be0a6903e0b4"
down_revision: str | None = "308339b37b8b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "house",
        "duration_type",
        existing_type=sa.VARCHAR(),
        nullable=False,
        new_column_name="hold_type",
    )


def downgrade() -> None:
    op.alter_column(
        "house",
        "hold_type",
        existing_type=sa.VARCHAR(),
        nullable=False,
        new_column_name="duration_type",
    )
