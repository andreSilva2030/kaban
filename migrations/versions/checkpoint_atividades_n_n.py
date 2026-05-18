"""Add checkpoint_tarefa_atividades junction table

Revision ID: checkpoint_atividades_n_n
Revises: ac4a1fa41832
Create Date: 2026-05-18 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'checkpoint_atividades_n_n'
down_revision = 'ac4a1fa41832'
branch_labels = None
depends_on = None


def upgrade():
    # Create junction table
    op.create_table(
        'checkpoint_tarefa_atividades',
        sa.Column('id_checkpoint_tarefa', sa.Integer(), nullable=False),
        sa.Column('id_atividade', sa.Integer(), nullable=False),
        sa.Column('status', sa.Integer(), nullable=True, default=0),
        sa.Column('data_conclusao', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ['id_checkpoint_tarefa'],
            ['checkpoint_tarefas.id_checkpoint_tarefa'],
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(
            ['id_atividade'],
            ['atividades.id_atividade']
        ),
        sa.PrimaryKeyConstraint('id_checkpoint_tarefa', 'id_atividade')
    )

    # Migrate existing data: copy id_atividade to junction table
    op.execute("""
        INSERT INTO checkpoint_tarefa_atividades (id_checkpoint_tarefa, id_atividade, status)
        SELECT id_checkpoint_tarefa, id_atividade, status
        FROM checkpoint_tarefas
        WHERE id_atividade IS NOT NULL
    """)

    # Remove old id_atividade column from checkpoint_tarefas
    op.drop_constraint(
        'checkpoint_tarefas_id_atividade_fkey',
        'checkpoint_tarefas',
        type_='foreignkey'
    )
    op.drop_column('checkpoint_tarefas', 'id_atividade')


def downgrade():
    # Add back id_atividade column (first one for rollback)
    op.add_column(
        'checkpoint_tarefas',
        sa.Column(
            'id_atividade',
            sa.Integer(),
            sa.ForeignKey('atividades.id_atividade'),
            nullable=True
        )
    )

    # Restore data from junction (only first activity per checkpoint)
    op.execute("""
        UPDATE checkpoint_tarefas
        SET id_atividade = sub.id_atividade
        FROM (
            SELECT id_checkpoint_tarefa, id_atividade,
                   ROW_NUMBER() OVER (PARTITION BY id_checkpoint_tarefa ORDER BY id_atividade) as rn
            FROM checkpoint_tarefa_atividades
        ) AS sub
        WHERE checkpoint_tarefas.id_checkpoint_tarefa = sub.id_checkpoint_tarefa
        AND sub.rn = 1
    """)

    # Drop junction table
    op.drop_table('checkpoint_tarefa_atividades')