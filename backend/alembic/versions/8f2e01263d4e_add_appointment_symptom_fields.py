"""Add appointment symptom fields

Revision ID: 8f2e01263d4e
Revises: 94957fe00ca2
Create Date: 2026-09-26 15:31:17.253688

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8f2e01263d4e'
down_revision: Union[str, Sequence[str], None] = '94957fe00ca2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('appointments', schema=None) as batch_op:
        batch_op.add_column(sa.Column('predicted_condition', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('symptom_analysis_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key('fk_appointments_symptom_analysis_id', 'symptom_analysis_logs', ['symptom_analysis_id'], ['id'], ondelete='SET NULL')


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('appointments', schema=None) as batch_op:
        batch_op.drop_constraint('fk_appointments_symptom_analysis_id', type_='foreignkey')
        batch_op.drop_column('symptom_analysis_id')
        batch_op.drop_column('predicted_condition')

    # ### end Alembic commands ###
