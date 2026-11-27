"""require shipped timestamp for delivered and returned orders

Revision ID: 6463d655fa7b
Revises: c20b916526d5
Create Date: 2026-11-25 21:16:37.788290

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6463d655fa7b'
down_revision: Union[str, Sequence[str], None] = 'c20b916526d5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Written by hand: autogenerate can't see changes to the text inside a CHECK.
CONSTRAINT = "ck_orders_shipped_has_timestamp"
OLD_RULE = "status != 'shipped' OR shipped_at IS NOT NULL"
NEW_RULE = "status NOT IN ('shipped', 'delivered', 'returned') OR shipped_at IS NOT NULL"


def upgrade() -> None:
    """Delivered and returned orders must also have a shipped_at."""
    op.drop_constraint(CONSTRAINT, "orders", type_="check")
    op.create_check_constraint(CONSTRAINT, "orders", NEW_RULE)


def downgrade() -> None:
    """Back to the old rule (only 'shipped' needs shipped_at)."""
    op.drop_constraint(CONSTRAINT, "orders", type_="check")
    op.create_check_constraint(CONSTRAINT, "orders", OLD_RULE)
