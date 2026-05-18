from datetime import datetime
from app.extensions import db


class Atividade(db.Model):
    __tablename__ = 'atividades'

    id_atividade = db.Column(db.Integer, primary_key=True)
    titulo_atividade = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    duracao = db.Column(db.Integer)
    categoria = db.Column(db.String(255))  # Para armazenar seleções como 'Apresentação, Treinamento, etc'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id_atividade': self.id_atividade,
            'titulo_atividade': self.titulo_atividade,
            'descricao': self.descricao,
            'duracao': self.duracao,
            'categoria': self.categoria,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }