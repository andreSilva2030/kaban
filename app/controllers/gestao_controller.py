from app.extensions import db
from app.models.gestao import DivisaoBandeira, GrupoTrabalho, Responsavel, Loja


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


class GrupoController:
    @staticmethod
    def listar_todos():
        return GrupoTrabalho.query.all()

    @staticmethod
    def buscar_por_id(id_grupo):
        return GrupoTrabalho.query.get(id_grupo)

    @staticmethod
    def criar(data):
        grupo = GrupoTrabalho(
            nome_grupo=data.get('nome_grupo'),
            descricao=data.get('descricao')
        )
        db.session.add(grupo)
        db.session.commit()
        return grupo

    @staticmethod
    def atualizar(id_grupo, data):
        grupo = GrupoTrabalho.query.get(id_grupo)
        if not grupo:
            return None
        if 'nome_grupo' in data:
            grupo.nome_grupo = data['nome_grupo']
        if 'descricao' in data:
            grupo.descricao = data['descricao']
        db.session.commit()
        return grupo

    @staticmethod
    def excluir(id_grupo):
        grupo = GrupoTrabalho.query.get(id_grupo)
        if grupo:
            db.session.delete(grupo)
            db.session.commit()
            return True
        return False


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
            nome_loja=data.get('nome_loja'),
            cnpj=data.get('cnpj'),
            endereco=data.get('endereco'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            ativa=data.get('ativa', 1)
        )
        db.session.add(loja)
        db.session.commit()
        return loja

    @staticmethod
    def atualizar(id_loja, data):
        loja = Loja.query.get(id_loja)
        if not loja:
            return None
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