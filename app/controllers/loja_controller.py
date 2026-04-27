from app.extensions import db
from app.models.loja import Loja


class LojaController:
    @staticmethod
    def listar_todas():
        return Loja.query.all()

    @staticmethod
    def listar_ativas():
        return Loja.query.filter_by(ativa=1).all()

    @staticmethod
    def buscar_por_id(id_loja):
        return Loja.query.get(id_loja)

    @staticmethod
    def criar(data):
        loja = Loja(
            id_grupo=data.get('id_grupo'),
            nome_loja=data.get('nome_loja'),
            cnpj=data.get('cnpj'),
            endereco=data.get('endereco'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            ativa=data.get('ativa', 1),
            qtd_pessoas=data.get('qtd_pessoas', 0),
            qtd_sku=data.get('qtd_sku', 0)
        )
        db.session.add(loja)
        db.session.commit()
        return loja

    @staticmethod
    def atualizar(id_loja, data):
        loja = Loja.query.get(id_loja)
        if not loja:
            return None
        if 'id_grupo' in data:
            loja.id_grupo = data['id_grupo']
        if 'nome_loja' in data:
            loja.nome_loja = data['nome_loja']
        if 'cnpj' in data:
            loja.cnpj = data['cnpj']
        if 'endereco' in data:
            loja.endereco = data['endereco']
        if 'cidade' in data:
            loja.cidade = data['cidade']
        if 'estado' in data:
            loja.estado = data['estado']
        if 'ativa' in data:
            loja.ativa = data['ativa']
        if 'qtd_pessoas' in data:
            loja.qtd_pessoas = data['qtd_pessoas']
        if 'qtd_sku' in data:
            loja.qtd_sku = data['qtd_sku']
        db.session.commit()
        return loja

    @staticmethod
    def excluir(id_loja):
        loja = Loja.query.get(id_loja)
        if loja:
            db.session.delete(loja)
            db.session.commit()
            return True
        return False