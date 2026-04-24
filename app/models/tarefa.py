from datetime import datetime
from app.extensions import db


class Tarefa(db.Model):
    __tablename__ = 'tarefas'

    id_tarefa = db.Column(db.Integer, primary_key=True)
    titulo_tarefa = db.Column(db.String(200), nullable=False)
    data_inicio = db.Column(db.Date, nullable=True)
    data_fim = db.Column(db.Date, nullable=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id_tarefa': self.id_tarefa,
            'titulo_tarefa': self.titulo_tarefa,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'status': self.status
        }