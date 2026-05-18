from app.extensions import db
from app.models.grupo import GrupoTrabalho
from app.models.loja import Loja


class GrupoController:
    @staticmethod
    def listar_todos():
        from sqlalchemy.orm import joinedload
        return GrupoTrabalho.query.options(joinedload(GrupoTrabalho.responsavel)).all()

    @staticmethod
    def listar_ativos():
        return GrupoTrabalho.query.filter_by(ativo=1).all()

    @staticmethod
    def buscar_por_id(id_grupo):
        return GrupoTrabalho.query.get(id_grupo)

    @staticmethod
    def criar(data):
        grupo = GrupoTrabalho(
            id_divisao=data.get('id_divisao'),
            id_responsavel=data.get('id_responsavel'),
            nome_grupo=data.get('nome_grupo'),
            descricao=data.get('descricao'),
            data_inicio=data.get('data_inicio'),
            data_fim=data.get('data_fim'),
            ativo=data.get('ativo', 1)
        )
        db.session.add(grupo)
        db.session.commit()
        return grupo

    @staticmethod
    def atualizar(id_grupo, data):
        grupo = GrupoTrabalho.query.get(id_grupo)
        if not grupo:
            return None
        if 'id_divisao' in data:
            grupo.id_divisao = data['id_divisao']
        if 'id_responsavel' in data:
            grupo.id_responsavel = data['id_responsavel']
        if 'nome_grupo' in data:
            grupo.nome_grupo = data['nome_grupo']
        if 'descricao' in data:
            grupo.descricao = data['descricao']
        if 'data_inicio' in data:
            grupo.data_inicio = data['data_inicio']
        if 'data_fim' in data:
            grupo.data_fim = data['data_fim']
        if 'ativo' in data:
            grupo.ativo = data['ativo']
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