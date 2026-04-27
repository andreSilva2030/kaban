from flask import Blueprint, render_template, request, redirect, url_for
from app.controllers.divisao_controller import DivisaoController
from app.controllers.grupo_controller import GrupoController
from app.controllers.responsavel_controller import ResponsavelController
from app.controllers.loja_controller import LojaController
from app.controllers.checkpoint_tarefa_controller import CheckpointTarefaController
from app.controllers.atividade_controller import AtividadeController
from app.models import DivisaoBandeira, GrupoTrabalho, Responsavel, Loja, CheckpointTarefa, Atividade
import json

bp = Blueprint('gestao', __name__, url_prefix='/gestao')


@bp.route('/')
def index():
    return render_template('gestao/index.html')


@bp.route('/painel')
def painel():
    from app.models import Loja, Atividade
    import json
    
    total_divisoes = DivisaoBandeira.query.count()
    total_grupos = GrupoTrabalho.query.count()
    total_responsaveis = Responsavel.query.count()
    total_lojas = Loja.query.count()
    total_atividades = Atividade.query.count()
    tarefas = CheckpointTarefaController.listar_todas()
    divisoes = DivisaoController.listar_todas()
    grupos = GrupoController.listar_todos()
    divisoes_json = json.dumps([{'id_divisao': d.id_divisao, 'nome_divisao': d.nome_divisao} for d in divisoes])
    grupos_json = json.dumps([{'id_grupo': g.id_grupo, 'nome_grupo': g.nome_grupo, 'id_divisao': g.id_divisao} for g in grupos])
    
    return render_template('gestao/painel.html',
                        total_divisoes=total_divisoes,
                        total_grupos=total_grupos,
                        total_responsaveis=total_responsaveis,
                        total_lojas=total_lojas,
                        total_atividades=total_atividades,
                        tarefas=tarefas,
                        divisoes=divisoes,
                        grupos=grupos,
                        divisoes_json=divisoes_json,
                        grupos_json=grupos_json)


@bp.route('/tarefas')
def tarefas():
    from app.models import Loja, Atividade
    import json
    
    tarefas = CheckpointTarefaController.listar_todas()
    grupos = GrupoController.listar_todos()
    lojas = Loja.query.all()
    atividades_list = AtividadeController.listar_todas()
    grupos_json = json.dumps([{'id_grupo': g.id_grupo, 'nome_grupo': g.nome_grupo} for g in grupos])
    lojas_json = json.dumps([{
        'id_loja': l.id_loja,
        'nome_loja': l.nome_loja,
        'id_grupo': l.id_grupo,
        'grupo_nome': l.grupo.nome_grupo if l.grupo else None
    } for l in lojas])
    atividades_json = json.dumps([{'id_atividade': a.id_atividade, 'titulo_atividade': a.titulo_atividade} for a in atividades_list])
    
    return render_template('gestao/tarefas.html',
                        tarefas=tarefas,
                        grupos_json=grupos_json,
                        lojas_json=lojas_json,
                        atividades_json=atividades_json)


@bp.route('/divisoes')
def divisoes():
    divisoes = DivisaoController.listar_todas()
    return render_template('gestao/divisoes.html', divisoes=divisoes)


@bp.route('/divisoes/criar', methods=['POST'])
def criar_divisao():
    DivisaoController.criar(request.form.to_dict())
    return redirect(url_for('gestao.divisoes'))


@bp.route('/divisoes/<int:id>/excluir', methods=['POST'])
def excluir_divisao(id):
    DivisaoController.excluir(id)
    return redirect(url_for('gestao.divisoes'))


@bp.route('/grupos')
def grupos():
    grupos = GrupoController.listar_todos()
    responsaveis = ResponsavelController.listar_todos()
    divisoes = DivisaoController.listar_todas()
    return render_template('gestao/grupos.html', grupos=grupos, responsaveis=responsaveis, divisoes=divisoes)


@bp.route('/grupos/criar', methods=['POST'])
def criar_grupo():
    data = request.form.to_dict()
    if data.get('data_inicio'):
        from datetime import datetime
        data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%d').date()
    if data.get('data_fim'):
        from datetime import datetime
        data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%d').date()
    if data.get('id_divisao') == '':
        data['id_divisao'] = None
    elif data.get('id_divisao'):
        data['id_divisao'] = int(data['id_divisao'])
    if data.get('id_responsavel') == '':
        data['id_responsavel'] = None
    elif data.get('id_responsavel'):
        data['id_responsavel'] = int(data['id_responsavel'])
    GrupoController.criar(data)
    return redirect(url_for('gestao.grupos'))


@bp.route('/grupos/<int:id>/excluir', methods=['POST'])
def excluir_grupo(id):
    GrupoController.excluir(id)
    return redirect(url_for('gestao.grupos'))


@bp.route('/responsaveis')
def responsaveis():
    responsaveis = ResponsavelController.listar_todos()
    return render_template('gestao/responsaveis.html', responsaveis=responsaveis)


@bp.route('/responsaveis/criar', methods=['POST'])
def criar_responsavel():
    ResponsavelController.criar(request.form.to_dict())
    return redirect(url_for('gestao.responsaveis'))


@bp.route('/responsaveis/<int:id>/excluir', methods=['POST'])
def excluir_responsavel(id):
    ResponsavelController.excluir(id)
    return redirect(url_for('gestao.responsaveis'))


@bp.route('/lojas')
def lojas():
    lojas = LojaController.listar_todas()
    grupos = GrupoController.listar_todos()
    return render_template('gestao/lojas.html', lojas=lojas, grupos=grupos)


@bp.route('/lojas/criar', methods=['POST'])
def criar_loja():
    data = request.form.to_dict()
    if data.get('id_grupo') and data['id_grupo'] == '':
        data['id_grupo'] = None
    elif data.get('id_grupo'):
        data['id_grupo'] = int(data['id_grupo'])
    LojaController.criar(data)
    return redirect(url_for('gestao.lojas'))


@bp.route('/lojas/<int:id>/excluir', methods=['POST'])
def excluir_loja(id):
    LojaController.excluir(id)
    return redirect(url_for('gestao.lojas'))


@bp.route('/lojas/<int:id>/editar')
def editar_loja(id):
    loja = LojaController.buscar_por_id(id)
    if not loja:
        return redirect(url_for('gestao.lojas'))
    grupos = GrupoController.listar_todos()
    return render_template('gestao/loja_edit.html', loja=loja, grupos=grupos)


@bp.route('/lojas/<int:id>/atualizar', methods=['POST'])
def atualizar_loja(id):
    data = request.form.to_dict()
    if data.get('id_grupo') and data['id_grupo'] == '':
        data['id_grupo'] = None
    elif data.get('id_grupo'):
        data['id_grupo'] = int(data['id_grupo'])
    if 'qtd_pessoas' in data:
        data['qtd_pessoas'] = int(data['qtd_pessoas'])
    if 'ativa' in data:
        data['ativa'] = int(data['ativa'])
    LojaController.atualizar(id, data)
    return redirect(url_for('gestao.lojas'))


@bp.route('/atividades')
def atividades():
    atividades = AtividadeController.listar_todas()
    return render_template('gestao/atividades.html', atividades=atividades)


@bp.route('/atividades/criar', methods=['POST'])
def criar_atividade():
    AtividadeController.criar(request.form.to_dict())
    return redirect(url_for('gestao.atividades'))


@bp.route('/atividades/<int:id>/excluir', methods=['POST'])
def excluir_atividade(id):
    AtividadeController.excluir(id)
    return redirect(url_for('gestao.atividades'))