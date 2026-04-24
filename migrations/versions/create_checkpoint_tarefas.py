from alembic import op
import sqlalchemy as sa
from datetime import datetime


revision = 'create_checkpoint_tarefas'
down_revision = 'b89a5cdff3ad'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'checkpoint_tarefas',
        sa.Column('id_checkpoint_tarefa', sa.Integer(), primary_key=True),
        sa.Column('id_loja', sa.Integer(), sa.ForeignKey('lojas.id_loja'), nullable=True),
        sa.Column('id_atividade', sa.Integer(), sa.ForeignKey('atividades.id_atividade'), nullable=True),
        sa.Column('titulo_checkpoint', sa.String(200), nullable=False),
        sa.Column('detalhes', sa.Text(), nullable=True),
        sa.Column('data_inicio', sa.Date(), nullable=True),
        sa.Column('data_fim', sa.Date(), nullable=True),
        sa.Column('criado_em', sa.DateTime(), default=datetime.utcnow),
        sa.Column('status', sa.Integer(), default=0)
    )


def downgrade():
    op.drop_table('checkpoint_tarefas')