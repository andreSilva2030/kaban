from app.extensions import db
from app.models.responsavel import Responsavel


class ResponsavelController:
    @staticmethod
    def listar_todos():
        return Responsavel.query.all()

    @staticmethod
    def listar_ativos():
        return Responsavel.query.filter_by(ativo=1).all()

    @staticmethod
    def buscar_por_id(id_responsavel):
        return Responsavel.query.get(id_responsavel)

    @staticmethod
    def criar(data):
        responsavel = Responsavel(
            nome=data.get('nome'),
            email=data.get('email'),
            cargo=data.get('cargo'),
            ativo=data.get('ativo', 1)
        )
        db.session.add(responsavel)
        db.session.commit()
        return responsavel

    @staticmethod
    def atualizar(id_responsavel, data):
        responsavel = Responsavel.query.get(id_responsavel)
        if not responsavel:
            return None
        if 'nome' in data:
            responsavel.nome = data['nome']
        if 'email' in data:
            responsavel.email = data['email']
        if 'cargo' in data:
            responsavel.cargo = data['cargo']
        if 'ativo' in data:
            responsavel.ativo = data['ativo']
        db.session.commit()
        return responsavel

    @staticmethod
    def excluir(id_responsavel):
        responsavel = Responsavel.query.get(id_responsavel)
        if responsavel:
            db.session.delete(responsavel)
            db.session.commit()
            return True
        return False