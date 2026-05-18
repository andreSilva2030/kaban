from flask import Blueprint, render_template, redirect, url_for, request, jsonify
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
    data['id_grupo'] = int(data['id_grupo']) if data.get('id_grupo') else None

    import json
    if data.get('id_atividades'):
        try:
            data['id_atividades'] = json.loads(data['id_atividades'])
        except:
            data['id_atividades'] = [int(x) for x in data['id_atividades'].split(',') if x]
    else:
        data['id_atividades'] = []

    CheckpointTarefaController.criar(data)
    return redirect(url_for('gestao.tarefas'))


@bp.route('/tarefa/<int:id_tarefa>/editar')
def editar_tarefa(id_tarefa):
    from app.models import Loja, Atividade, GrupoTrabalho
    tarefa = CheckpointTarefaController.buscar_por_id(id_tarefa)
    if not tarefa:
        return redirect(url_for('gestao.tarefas'))
    
    lojas = Loja.query.all()
    atividades = Atividade.query.all()
    grupos = GrupoTrabalho.query.all()
    
    return render_template('gestao/tarefa_edit.html', 
                         tarefa=tarefa, 
                         lojas=lojas, 
                         atividades=atividades,
                         grupos=grupos)


@bp.route('/tarefa/<int:id_tarefa>/atualizar', methods=['POST'])
def atualizar_tarefa(id_tarefa):
    import json
    data = request.form.to_dict()
    data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%dT%H:%M') if data.get('data_inicio') else None
    data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%dT%H:%M') if data.get('data_fim') else None
    data['id_loja'] = int(data['id_loja']) if data.get('id_loja') else None
    data['id_grupo'] = int(data['id_grupo']) if data.get('id_grupo') else None

    if data.get('id_atividades'):
        try:
            data['id_atividades'] = json.loads(data['id_atividades'])
        except:
            data['id_atividades'] = [int(x) for x in data['id_atividades'].split(',') if x]
    else:
        data['id_atividades'] = []

    CheckpointTarefaController.atualizar(id_tarefa, data)
    return redirect(url_for('gestao.tarefas'))


@bp.route('/tarefa/<int:id_tarefa>/concluir', methods=['POST'])
def concluir_tarefa(id_tarefa):
    CheckpointTarefaController.atualizar(id_tarefa, {'status': 1})
    return redirect(request.referrer or url_for('gestao.painel'))


@bp.route('/tarefa/<int:id_tarefa>/reabrir', methods=['POST'])
def reabrir_tarefa(id_tarefa):
    CheckpointTarefaController.atualizar(id_tarefa, {'status': 0})
    return redirect(request.referrer or url_for('gestao.painel'))


@bp.route('/tarefa/<int:id_tarefa>/excluir', methods=['POST'])
def excluir_tarefa(id_tarefa):
    CheckpointTarefaController.excluir(id_tarefa)
    return redirect(request.referrer or url_for('gestao.painel'))


@bp.route('/api/tarefas', methods=['GET'])
def api_listar():
    tarefas = CheckpointTarefaController.listar_todas()
    return jsonify([t.to_dict() for t in tarefas])


@bp.route('/api/tarefas', methods=['POST'])
def api_criar():
    import json
    data = request.get_json()
    if data.get('data_inicio'):
        data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%dT%H:%M')
    if data.get('data_fim'):
        data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%dT%H:%M')
    if data.get('id_atividades') and isinstance(data['id_atividades'], list):
        data['id_atividades'] = [int(x) for x in data['id_atividades']]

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