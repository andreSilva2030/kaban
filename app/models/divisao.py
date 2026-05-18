from datetime import datetime
from app.extensions import db


class DivisaoBandeira(db.Model):
    __tablename__ = 'divisoes_bandeira'

    id_divisao = db.Column(db.Integer, primary_key=True)
    nome_divisao = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    grupos = db.relationship('GrupoTrabalho', back_populates='divisao', lazy=True)

    def to_dict(self):
        return {
            'id_divisao': self.id_divisao,
            'nome_divisao': self.nome_divisao,
            'descricao': self.descricao,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }