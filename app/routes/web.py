from flask import Blueprint, redirect, url_for, request, jsonify
from app.controllers.checkpoint_tarefa_controller import CheckpointTarefaController
from datetime import datetime

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    return redirect(url_for('gestao.painel'))


@bp.route('/tarefa/criar', methods=['POST'])
def criar_tarefa():
    data = request.form.to_dict()
    data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%dT%H:%M') if data.get('data_inicio') else None
    data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%dT%H:%M') if data.get('data_fim') else None
    data['id_loja'] = int(data['id_loja']) if data.get('id_loja') else None
    data['id_atividade'] = int(data['id_atividade']) if data.get('id_atividade') else None
    
    CheckpointTarefaController.criar(data)
    return redirect(url_for('gestao.tarefas'))


@bp.route('/tarefa/<int:id_tarefa>/concluir', methods=['POST'])
def concluir_tarefa(id_tarefa):
    CheckpointTarefaController.atualizar(id_tarefa, {'status': 1})
    return redirect(url_for('gestao.painel'))


@bp.route('/tarefa/<int:id_tarefa>/reabrir', methods=['POST'])
def reabrir_tarefa(id_tarefa):
    CheckpointTarefaController.atualizar(id_tarefa, {'status': 0})
    return redirect(url_for('gestao.painel'))


@bp.route('/tarefa/<int:id_tarefa>/excluir', methods=['POST'])
def excluir_tarefa(id_tarefa):
    CheckpointTarefaController.excluir(id_tarefa)
    return redirect(url_for('gestao.painel'))


@bp.route('/api/tarefas', methods=['GET'])
def api_listar():
    tarefas = CheckpointTarefaController.listar_todas()
    return jsonify([t.to_dict() for t in tarefas])


@bp.route('/api/tarefas', methods=['POST'])
def api_criar():
    data = request.get_json()
    if data.get('data_inicio'):
        data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%dT%H:%M')
    if data.get('data_fim'):
        data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%dT%H:%M')
    
    tarefa = CheckpointTarefaController.criar(data)
    return jsonify(tarefa.to_dict()), 201


@bp.route('/api/tarefas/<int:id_tarefa>', methods=['GET'])
def api_ver(id_tarefa):
    tarefa = CheckpointTarefaController.buscar_por_id(id_tarefa)
    if tarefa:
        return jsonify(tarefa.to_dict())
    return jsonify({'error': 'Tarefa não encontrada'}), 404


@bp.route('/api/tarefas/<int:id_tarefa>', methods=['PUT'])
def api_atualizar(id_tarefa):
    data = request.get_json()
    if data.get('data_inicio'):
        data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%dT%H:%M')
    if data.get('data_fim'):
        data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%dT%H:%M')
    
    tarefa = CheckpointTarefaController.atualizar(id_tarefa, data)
    if tarefa:
        return jsonify(tarefa.to_dict())
    return jsonify({'error': 'Tarefa não encontrada'}), 404


@bp.route('/api/tarefas/<int:id_tarefa>', methods=['DELETE'])
def api_excluir(id_tarefa):
    if CheckpointTarefaController.excluir(id_tarefa):
        return jsonify({'success': True})
    return jsonify({'error': 'Tarefa não encontrada'}), 404