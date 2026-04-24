from app.extensions import db
from app.models.atividade import Atividade


class AtividadeController:
    @staticmethod
    def listar_todas():
        return Atividade.query.all()

    @staticmethod
    def buscar_por_id(id_atividade):
        return Atividade.query.get(id_atividade)

    @staticmethod
    def criar(data):
        atividade = Atividade(
            titulo_atividade=data.get('titulo_atividade'),
            descricao=data.get('descricao'),
            duracao=data.get('duracao')
        )
        db.session.add(atividade)
        db.session.commit()
        return atividade

    @staticmethod
    def atualizar(id_atividade, data):
        atividade = Atividade.query.get(id_atividade)
        if not atividade:
            return None
        if 'titulo_atividade' in data:
            atividade.titulo_atividade = data['titulo_atividade']
        if 'descricao' in data:
            atividade.descricao = data['descricao']
        if 'duracao' in data:
            atividade.duracao = data['duracao']
        db.session.commit()
        return atividade

    @staticmethod
    def excluir(id_atividade):
        atividade = Atividade.query.get(id_atividade)
        if atividade:
            db.session.delete(atividade)
            db.session.commit()
            return True
        return False