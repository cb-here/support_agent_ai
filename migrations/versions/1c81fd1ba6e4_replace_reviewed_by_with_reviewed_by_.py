"""replace reviewed_by with reviewed_by_agent_id in refunds

Revision ID: 1c81fd1ba6e4
Revises: 8fb4357bea8f
Create Date: 2026-12-20 12:24:30.492148

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1c81fd1ba6e4'
down_revision: Union[str, Sequence[str], None] = '8fb4357bea8f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('refunds', sa.Column('reviewed_by_agent_id', sa.Integer(), nullable=True))
    op.create_foreign_key("fk_refunds_reviewed_by_agent_id", 'refunds', 'agents', ['reviewed_by_agent_id'], ['id'], ondelete='RESTRICT')

    op.execute(
        "UPDATE refunds SET reviewed_by_agent_id = agents.id "
        "FROM agents WHERE agents.name = refunds.reviewed_by"
    )

    op.drop_constraint("ck_refunds_reviewed_has_reviewer", "refunds", type_="check")
    op.drop_column('refunds', 'reviewed_by')
    op.create_check_constraint(
        "ck_refunds_reviewed_has_reviewer",
        "refunds",
        "status NOT IN ('approved', 'rejected') OR (reviewed_at IS NOT NULL AND reviewed_by_agent_id IS NOT NULL)",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_refunds_reviewed_has_reviewer", "refunds", type_="check")
    op.add_column('refunds', sa.Column('reviewed_by', sa.VARCHAR(length=100), autoincrement=False, nullable=True))

    op.execute(
        "UPDATE refunds SET reviewed_by = agents.name "
        "FROM agents WHERE agents.id = refunds.reviewed_by_agent_id"
    )

    op.drop_constraint("fk_refunds_reviewed_by_agent_id", 'refunds', type_='foreignkey')
    op.drop_column('refunds', 'reviewed_by_agent_id')
    op.create_check_constraint(
        "ck_refunds_reviewed_has_reviewer",
        "refunds",
        "status NOT IN ('approved', 'rejected') OR (reviewed_at IS NOT NULL AND reviewed_by IS NOT NULL)",
    )
