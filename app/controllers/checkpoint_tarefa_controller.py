from app.extensions import db
from app.models.checkpoint_tarefa import CheckpointTarefa


class CheckpointTarefaController:
    @staticmethod
    def listar_todas():
        return CheckpointTarefa.query.order_by(CheckpointTarefa.criado_em.desc()).all()

    @staticmethod
    def buscar_por_id(id_checkpoint_tarefa):
        return CheckpointTarefa.query.get(id_checkpoint_tarefa)

    @staticmethod
    def criar(data):
        checkpoint = CheckpointTarefa(
            id_loja=data.get('id_loja') if data.get('id_loja') else None,
            id_atividade=data.get('id_atividade') if data.get('id_atividade') else None,
            titulo_checkpoint=data.get('titulo_checkpoint'),
            detalhes=data.get('detalhes'),
            data_inicio=data.get('data_inicio'),
            data_fim=data.get('data_fim'),
            status=data.get('status', 0)
        )
        db.session.add(checkpoint)
        db.session.commit()
        return checkpoint

    @staticmethod
    def atualizar(id_checkpoint_tarefa, data):
        checkpoint = CheckpointTarefa.query.get(id_checkpoint_tarefa)
        if not checkpoint:
            return None
        
        if 'titulo_checkpoint' in data:
            checkpoint.titulo_checkpoint = data['titulo_checkpoint']
        if 'detalhes' in data:
            checkpoint.detalhes = data['detalhes']
        if 'data_inicio' in data:
            checkpoint.data_inicio = data['data_inicio']
        if 'data_fim' in data:
            checkpoint.data_fim = data['data_fim']
        if 'status' in data:
            checkpoint.status = data['status']
        if 'id_loja' in data:
            checkpoint.id_loja = data['id_loja'] if data['id_loja'] else None
        if 'id_atividade' in data:
            checkpoint.id_atividade = data['id_atividade'] if data['id_atividade'] else None
        
        db.session.commit()
        return checkpoint

    @staticmethod
    def excluir(id_checkpoint_tarefa):
        checkpoint = CheckpointTarefa.query.get(id_checkpoint_tarefa)
        if checkpoint:
            db.session.delete(checkpoint)
            db.session.commit()
            return True
        return False

    @staticmethod
    def listar_por_status(status):
        return CheckpointTarefa.query.filter_by(status=status).order_by(CheckpointTarefa.criado_em.desc()).all()