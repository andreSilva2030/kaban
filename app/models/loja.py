from datetime import datetime
from app.extensions import db


class Loja(db.Model):
    __tablename__ = 'lojas'

    id_loja = db.Column(db.Integer, primary_key=True)
    id_grupo = db.Column(db.Integer, db.ForeignKey('grupos_trabalho.id_grupo'), nullable=True)
    nome_loja = db.Column(db.String(100), nullable=False)
    cnpj = db.Column(db.String(20))
    endereco = db.Column(db.String(200))
    cidade = db.Column(db.String(50))
    estado = db.Column(db.String(2))
    ativa = db.Column(db.Integer, default=1)
    qtd_pessoas = db.Column(db.Integer, default=0)
    qtd_sku = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    grupo = db.relationship('GrupoTrabalho', backref='lojas')

    def to_dict(self):
        return {
            'id_loja': self.id_loja,
            'id_grupo': self.id_grupo,
            'nome_loja': self.nome_loja,
            'cnpj': self.cnpj,
            'endereco': self.endereco,
            'cidade': self.cidade,
            'estado': self.estado,
            'ativa': self.ativa,
            'qtd_pessoas': self.qtd_pessoas,
            'qtd_sku': self.qtd_sku,
            'grupo_nome': self.grupo.nome_grupo if self.grupo else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }