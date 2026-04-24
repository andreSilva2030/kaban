from datetime import datetime
from app.extensions import db


class Responsavel(db.Model):
    __tablename__ = 'responsaveis'

    id_responsavel = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    cargo = db.Column(db.String(50))
    ativo = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id_responsavel': self.id_responsavel,
            'nome': self.nome,
            'email': self.email,
            'cargo': self.cargo,
            'ativo': self.ativo,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }