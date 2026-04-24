from app.extensions import db
from app.models.divisao import DivisaoBandeira


class DivisaoController:
    @staticmethod
    def listar_todas():
        return DivisaoBandeira.query.all()

    @staticmethod
    def buscar_por_id(id_divisao):
        return DivisaoBandeira.query.get(id_divisao)

    @staticmethod
    def criar(data):
        divisao = DivisaoBandeira(
            nome_divisao=data.get('nome_divisao'),
            descricao=data.get('descricao')
        )
        db.session.add(divisao)
        db.session.commit()
        return divisao

    @staticmethod
    def atualizar(id_divisao, data):
        divisao = DivisaoBandeira.query.get(id_divisao)
        if not divisao:
            return None
        if 'nome_divisao' in data:
            divisao.nome_divisao = data['nome_divisao']
        if 'descricao' in data:
            divisao.descricao = data['descricao']
        db.session.commit()
        return divisao

    @staticmethod
    def excluir(id_divisao):
        divisao = DivisaoBandeira.query.get(id_divisao)
        if divisao:
            db.session.delete(divisao)
            db.session.commit()
            return True
        return False