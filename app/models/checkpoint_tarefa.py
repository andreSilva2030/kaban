from datetime import datetime
from app.extensions import db


class CheckpointTarefa(db.Model):
    __tablename__ = 'checkpoint_tarefas'

    id_checkpoint_tarefa = db.Column(db.Integer, primary_key=True)
    id_loja = db.Column(db.Integer, db.ForeignKey('lojas.id_loja'), nullable=True)
    id_grupo = db.Column(db.Integer, db.ForeignKey('grupos_trabalho.id_grupo'), nullable=True)
    titulo_checkpoint = db.Column(db.String(200), nullable=False)
    detalhes = db.Column(db.Text)
    data_inicio = db.Column(db.DateTime, nullable=True)
    data_fim = db.Column(db.DateTime, nullable=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Integer, default=0)

    loja = db.relationship('Loja', backref='checkpoint_tarefas')
    grupo = db.relationship('GrupoTrabalho', backref='checkpoint_tarefas')
    checkpoint_atividades = db.relationship(
        'CheckpointTarefaAtividade',
        backref='checkpoint',
        cascade='all, delete-orphan'
    )

    def to_dict(self):
        return {
            'id_checkpoint_tarefa': self.id_checkpoint_tarefa,
            'id_loja': self.id_loja,
            'id_grupo': self.id_grupo,
            'titulo_checkpoint': self.titulo_checkpoint,
            'detalhes': self.detalhes,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'status': self.status,
            'loja_nome': self.loja.nome_loja if self.loja else None,
            'atividades': [ca.atividade.titulo_atividade for ca in self.checkpoint_atividades if ca.atividade]
        }


class CheckpointTarefaAtividade(db.Model):
    __tablename__ = 'checkpoint_tarefa_atividades'

    id_checkpoint_tarefa = db.Column(
        db.Integer,
        db.ForeignKey('checkpoint_tarefas.id_checkpoint_tarefa'),
        primary_key=True
    )
    id_atividade = db.Column(
        db.Integer,
        db.ForeignKey('atividades.id_atividade'),
        primary_key=True
    )
    status = db.Column(db.Integer, default=0)
    data_conclusao = db.Column(db.DateTime, nullable=True)

    atividade = db.relationship('Atividade', backref='checkpoint_tarefa_atividades')