from app.extensions import db
from app.models.tarefa import Tarefa


class TarefaController:
    @staticmethod
    def listar_todas():
        return Tarefa.query.order_by(Tarefa.criado_em.desc()).all()

    @staticmethod
    def buscar_por_id(id_tarefa):
        return Tarefa.query.get(id_tarefa)

    @staticmethod
    def criar(data):
        tarefa = Tarefa(
            titulo_tarefa=data.get('titulo_tarefa'),
            data_inicio=data.get('data_inicio'),
            data_fim=data.get('data_fim'),
            status=data.get('status', 0)
        )
        db.session.add(tarefa)
        db.session.commit()
        return tarefa

    @staticmethod
    def atualizar(id_tarefa, data):
        tarefa = Tarefa.query.get(id_tarefa)
        if not tarefa:
            return None
        
        if 'titulo_tarefa' in data:
            tarefa.titulo_tarefa = data['titulo_tarefa']
        if 'data_inicio' in data:
            tarefa.data_inicio = data['data_inicio']
        if 'data_fim' in data:
            tarefa.data_fim = data['data_fim']
        if 'status' in data:
            tarefa.status = data['status']
        
        db.session.commit()
        return tarefa

    @staticmethod
    def excluir(id_tarefa):
        tarefa = Tarefa.query.get(id_tarefa)
        if tarefa:
            db.session.delete(tarefa)
            db.session.commit()
            return True
        return False

    @staticmethod
    def listar_por_status(status):
        return Tarefa.query.filter_by(status=status).order_by(Tarefa.criado_em.desc()).all()