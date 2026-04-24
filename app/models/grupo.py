from datetime import datetime
from app.extensions import db


class GrupoTrabalho(db.Model):
    __tablename__ = 'grupos_trabalho'

    id_grupo = db.Column(db.Integer, primary_key=True)
    id_divisao = db.Column(db.Integer, db.ForeignKey('divisoes_bandeira.id_divisao'), nullable=True)
    id_responsavel = db.Column(db.Integer, db.ForeignKey('responsaveis.id_responsavel'), nullable=True)
    nome_grupo = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    data_inicio = db.Column(db.Date, nullable=True)
    data_fim = db.Column(db.Date, nullable=True)
    ativo = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    divisao = db.relationship('DivisaoBandeira', foreign_keys=[id_divisao])

    def to_dict(self):
        return {
            'id_grupo': self.id_grupo,
            'id_divisao': self.id_divisao,
            'id_responsavel': self.id_responsavel,
            'nome_grupo': self.nome_grupo,
            'descricao': self.descricao,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'ativo': self.ativo,
            'divisao_nome': self.divisao.nome_divisao if self.divisao else None,
            'responsavel_nome': self.responsavel.nome if self.responsavel else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }