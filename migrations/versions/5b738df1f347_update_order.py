
"""update order

Revision ID: 5b738df1f347
Revises: 831cad4a957c
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '5b738df1f347'
down_revision: Union[str, Sequence[str], None] = '831cad4a957c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # 1. Ajouter les colonnes temporairement nullable.
    op.add_column(
        'orders',
        sa.Column('subtotal', sa.Numeric(10, 2), nullable=True)
    )

    op.add_column(
        'orders',
        sa.Column('discount_amount', sa.Numeric(10, 2), nullable=True)
    )

    op.add_column(
        'orders',
        sa.Column('promo_code', sa.String(50), nullable=True)
    )

    # 2. Préserver les anciennes commandes.
    op.execute("""
        UPDATE orders
        SET
            subtotal = total,
            discount_amount = 0.00,
            promo_code = NULL
    """)

    # 3. Rendre les deux montants obligatoires.
    op.alter_column(
        'orders',
        'subtotal',
        existing_type=sa.Numeric(10, 2),
        nullable=False
    )

    op.alter_column(
        'orders',
        'discount_amount',
        existing_type=sa.Numeric(10, 2),
        nullable=False
    )


def downgrade() -> None:

    op.drop_column('orders', 'promo_code')
    op.drop_column('orders', 'discount_amount')
    op.drop_column('orders', 'subtotal')
