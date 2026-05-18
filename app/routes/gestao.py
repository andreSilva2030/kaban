from flask import Blueprint, render_template, request, redirect, url_for
from app.extensions import db
from app.controllers.divisao_controller import DivisaoController
from app.controllers.grupo_controller import GrupoController
from app.controllers.responsavel_controller import ResponsavelController
from app.controllers.loja_controller import LojaController
from app.controllers.checkpoint_tarefa_controller import CheckpointTarefaController
from app.controllers.atividade_controller import AtividadeController
from app.models import DivisaoBandeira, GrupoTrabalho, Responsavel, Loja, CheckpointTarefa, Atividade, CheckpointTarefaAtividade
import json

bp = Blueprint('gestao', __name__, url_prefix='/gestao')


@bp.route('/')
def index():
    return render_template('gestao/index.html')


@bp.route('/painel')
def painel():
    from app.models import Loja, Atividade, CheckpointTarefa
    from sqlalchemy import func
    import json
    
    total_divisoes = DivisaoBandeira.query.count()
    total_grupos = GrupoTrabalho.query.count()
    total_responsaveis = Responsavel.query.count()
    total_lojas = Loja.query.count()
    total_atividades = Atividade.query.count()
    
    # Novos KPIs consolidados (Médias)
    stats_lojas = db.session.query(
        func.avg(Loja.qtd_pessoas).label('media_pessoas'),
        func.avg(Loja.qtd_sku).label('media_sku')
    ).first()
    
    total_pessoas = round(stats_lojas.media_pessoas or 0, 1)
    total_sku = round(stats_lojas.media_sku or 0, 1)
    
    tarefas = db.session.query(CheckpointTarefa).all()
    
    # Dados para cálculo de Horas de Treinamento no frontend (filtrando apenas pela categoria Treinamento)
    tarefas_treinamento_json = json.dumps([
        t.to_dict() for t in tarefas 
        if t.status == 1 and t.atividade and t.atividade.categoria and "Treinamento" in t.atividade.categoria
    ])
    
    total_tarefas = len(tarefas)
    tarefas_concluidas = len([t for t in tarefas if t.status == 1])
    tarefas_pendentes = total_tarefas - tarefas_concluidas


    divisoes = DivisaoController.listar_todas()
    grupos = GrupoController.listar_todos()
    responsaveis = ResponsavelController.listar_todos()
    
    divisoes_json = json.dumps([{'id_divisao': d.id_divisao, 'nome_divisao': d.nome_divisao} for d in divisoes])
    grupos_json = json.dumps([{'id_grupo': g.id_grupo, 'nome_grupo': g.nome_grupo, 'id_divisao': g.id_divisao, 'id_responsavel': g.id_responsavel} for g in grupos])
    
    # Calcular aderência por Grupo
    for g in grupos:
        total_tarefas_grupo = db.session.query(func.count(CheckpointTarefa.id_checkpoint_tarefa))\
            .filter(CheckpointTarefa.id_grupo == g.id_grupo)\
            .scalar() or 0
        concluidas_grupo = db.session.query(func.count(CheckpointTarefa.id_checkpoint_tarefa))\
            .filter(CheckpointTarefa.id_grupo == g.id_grupo, CheckpointTarefa.status == 1)\
            .scalar() or 0
        g.aderencia_count = concluidas_grupo
        g.total_atividades = total_tarefas_grupo
        g.percentual_aderencia = round((concluidas_grupo / total_tarefas_grupo * 100), 1) if total_tarefas_grupo > 0 else 0
    
    # Calcular aderência por Loja
    lojas = Loja.query.all()
    for l in lojas:
        atividades_concluidas_loja = db.session.query(func.count(func.distinct(CheckpointTarefaAtividade.id_atividade)))\
            .join(CheckpointTarefa, CheckpointTarefaAtividade.id_checkpoint_tarefa == CheckpointTarefa.id_checkpoint_tarefa)\
            .filter(CheckpointTarefa.id_loja == l.id_loja, CheckpointTarefa.status == 1)\
            .scalar() or 0
        l.aderencia_count = atividades_concluidas_loja
        l.total_atividades = total_atividades
        l.percentual_aderencia = round((atividades_concluidas_loja / total_atividades * 100), 1) if total_atividades > 0 else 0
    
    lojas_json = json.dumps([{
        'id_loja': l.id_loja,
        'nome_loja': l.nome_loja,
        'id_grupos': [g.id_grupo for g in l.grupos],
        'percentual_aderencia': l.percentual_aderencia,
        'aderencia_count': l.aderencia_count,
        'total_atividades': l.total_atividades
    } for l in lojas])
    
    # Listar atividades
    atividades = AtividadeController.listar_todas()
    atividades_json = json.dumps([{
        'id_atividade': a.id_atividade,
        'titulo_atividade': a.titulo_atividade,
        'descricao': a.descricao,
        'duracao': a.duracao,
        'categoria': a.categoria
    } for a in atividades])
    
    return render_template('gestao/painel.html',
                        total_divisoes=total_divisoes,
                        total_grupos=total_grupos,
                        total_responsaveis=total_responsaveis,
                        total_lojas=total_lojas,
                        total_atividades=total_atividades,
                        total_pessoas=total_pessoas,
                        total_sku=total_sku,
                        tarefas_pendentes=tarefas_pendentes,
                        tarefas_concluidas=tarefas_concluidas,
                        tarefas_treinamento_json=tarefas_treinamento_json,

                        tarefas=tarefas,
                        divisoes=divisoes,
                        grupos=grupos,
                        responsaveis=responsaveis,
                        lojas=lojas,
                        atividades=atividades,
                        divisoes_json=divisoes_json,
                        grupos_json=grupos_json,
                        lojas_json=lojas_json,
                        atividades_json=atividades_json)


@bp.route('/tarefas')
def tarefas():
    from app.models import Loja, Atividade, GrupoTrabalho, Responsavel
    from sqlalchemy import func
    import json
    
    from sqlalchemy.orm import joinedload
    
    # Get filter parameters
    f_responsavel = request.args.get('f_responsavel')
    f_grupo = request.args.get('f_grupo')
    f_atividade = request.args.get('f_atividade')
    
    # Query base
    query = CheckpointTarefa.query\
        .options(joinedload(CheckpointTarefa.loja))\
        .options(joinedload(CheckpointTarefa.grupo).joinedload(GrupoTrabalho.responsavel))\
        .options(joinedload(CheckpointTarefa.checkpoint_atividades).joinedload(CheckpointTarefaAtividade.atividade))\
        .order_by(CheckpointTarefa.data_fim)
    
    tarefas = query.all()
    
    grupos = GrupoController.listar_todos()
    responsaveis = ResponsavelController.listar_todos()
    lojas = Loja.query.all()
    total_atividades = Atividade.query.count()
    
    # 1. Calcular progresso GLOBAL por Loja
    for l in lojas:
        atividades_concluidas_loja = db.session.query(func.count(func.distinct(CheckpointTarefaAtividade.id_atividade)))\
            .join(CheckpointTarefa, CheckpointTarefaAtividade.id_checkpoint_tarefa == CheckpointTarefa.id_checkpoint_tarefa)\
            .filter(CheckpointTarefa.id_loja == l.id_loja, CheckpointTarefa.status == 1)\
            .scalar() or 0
        l.aderencia_count = atividades_concluidas_loja
        l.total_atividades = total_atividades
        l.percentual_aderencia = round((atividades_concluidas_loja / total_atividades * 100), 1) if total_atividades > 0 else 0

    # 2. Calcular aderência ESPECÍFICA por Grupo
    for g in grupos:
        total_tarefas_grupo = db.session.query(func.count(CheckpointTarefa.id_checkpoint_tarefa))\
            .filter(CheckpointTarefa.id_grupo == g.id_grupo)\
            .scalar() or 0
            
        concluidas_grupo = db.session.query(func.count(CheckpointTarefa.id_checkpoint_tarefa))\
            .filter(CheckpointTarefa.id_grupo == g.id_grupo, CheckpointTarefa.status == 1)\
            .scalar() or 0
            
        g.aderencia_count = concluidas_grupo
        g.total_atividades = total_tarefas_grupo
        g.percentual_aderencia = round((concluidas_grupo / total_tarefas_grupo * 100), 1) if total_tarefas_grupo > 0 else 0

    atividades_list = AtividadeController.listar_todas()
    
    grupos_json = json.dumps([{
        'id_grupo': g.id_grupo, 
        'nome_grupo': g.nome_grupo, 
        'id_responsavel': g.id_responsavel,
        'responsavel_nome': g.responsavel.nome if g.responsavel else None,
        'data_inicio': g.data_inicio.isoformat() if g.data_inicio else None,
        'data_fim': g.data_fim.isoformat() if g.data_fim else None
    } for g in grupos])
    lojas_json = json.dumps([{
        'id_loja': l.id_loja,
        'nome_loja': l.nome_loja,
        'id_grupos': [g.id_grupo for g in l.grupos],
        'grupo_nome': l.grupos[0].nome_grupo if l.grupos else None
    } for l in lojas])
    atividades_json = json.dumps([{'id_atividade': a.id_atividade, 'titulo_atividade': a.titulo_atividade} for a in atividades_list])
    
    return render_template('gestao/tarefas.html',
                        tarefas=tarefas,
                        grupos=grupos,
                        lojas=lojas,
                        responsaveis=responsaveis,
                        atividades_list=atividades_list,
                        total_atividades_geral=total_atividades,
                        grupos_json=grupos_json,
                        lojas_json=lojas_json,
                        atividades_json=atividades_json,
                        f_responsavel=f_responsavel,
                        f_grupo=f_grupo,
                        f_atividade=f_atividade)


@bp.route('/tarefas/v2')
def tarefas_v2():
    from app.models import Loja
    import json
    
    grupos = GrupoController.listar_todos()
    lojas = Loja.query.all()
    atividades_list = AtividadeController.listar_todas()
    
    grupos_json = json.dumps([{
        'id_grupo': g.id_grupo, 
        'nome_grupo': g.nome_grupo, 
        'id_responsavel': g.id_responsavel,
        'responsavel_nome': g.responsavel.nome if g.responsavel else None,
        'data_inicio': g.data_inicio.isoformat() if g.data_inicio else None,
        'data_fim': g.data_fim.isoformat() if g.data_fim else None
    } for g in grupos])
    lojas_json = json.dumps([{
        'id_loja': l.id_loja,
        'nome_loja': l.nome_loja,
        'id_grupos': [g.id_grupo for g in l.grupos],
        'grupo_nome': l.grupos[0].nome_grupo if l.grupos else None
    } for l in lojas])
    atividades_json = json.dumps([{'id_atividade': a.id_atividade, 'titulo_atividade': a.titulo_atividade} for a in atividades_list])
    
    return render_template('gestao/v2tarefas.html',
                        grupos=grupos,
                        lojas=lojas,
                        atividades_list=atividades_list,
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


@bp.route('/grupos/<int:id>/editar')
def editar_grupo(id):
    grupo = GrupoController.buscar_por_id(id)
    if not grupo:
        return redirect(url_for('gestao.grupos'))
    responsaveis = ResponsavelController.listar_todos()
    divisoes = DivisaoController.listar_todas()
    return render_template('gestao/grupo_edit.html', grupo=grupo, responsaveis=responsaveis, divisoes=divisoes)


@bp.route('/grupos/<int:id>/atualizar', methods=['POST'])
def atualizar_grupo(id):
    data = request.form.to_dict()
    from datetime import datetime
    if data.get('data_inicio'):
        data['data_inicio'] = datetime.strptime(data['data_inicio'], '%Y-%m-%d').date()
    if data.get('data_fim'):
        data['data_fim'] = datetime.strptime(data['data_fim'], '%Y-%m-%d').date()
    
    if data.get('id_divisao') == '':
        data['id_divisao'] = None
    elif data.get('id_divisao'):
        data['id_divisao'] = int(data['id_divisao'])
        
    if data.get('id_responsavel') == '':
        data['id_responsavel'] = None
    elif data.get('id_responsavel'):
        data['id_responsavel'] = int(data['id_responsavel'])
        
    if 'ativo' in data:
        data['ativo'] = int(data['ativo'])
    
    GrupoController.atualizar(id, data)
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
    from app.models import Atividade, CheckpointTarefa
    from sqlalchemy import func
    
    lojas = LojaController.listar_todas()
    grupos = GrupoController.listar_todos()
    total_atividades = Atividade.query.count()
    
    # Calcular aderência para cada loja e preparar dados para o modal
    lojas_detalhes = {}
    for l in lojas:
        atividades_concluidas = db.session.query(func.count(func.distinct(CheckpointTarefaAtividade.id_atividade)))\
            .join(CheckpointTarefa, CheckpointTarefaAtividade.id_checkpoint_tarefa == CheckpointTarefa.id_checkpoint_tarefa)\
            .filter(CheckpointTarefa.id_loja == l.id_loja, CheckpointTarefa.status == 1)\
            .scalar() or 0
        
        l.aderencia_count = atividades_concluidas
        l.total_atividades = total_atividades
        l.percentual_aderencia = round((atividades_concluidas / total_atividades * 100), 1) if total_atividades > 0 else 0

        # Dados para o modal de visualização
        lojas_detalhes[l.id_loja] = {
            "nome_loja": l.nome_loja,
            "cnpj": l.cnpj or "-",
            "endereco": l.endereco or "-",
            "cidade": l.cidade or "-",
            "estado": l.estado or "-",
            "qtd_pessoas": l.qtd_pessoas or 0,
            "qtd_sku": l.qtd_sku or 0,
            "aderencia": l.percentual_aderencia,
            "aderencia_count": l.aderencia_count,
            "total_atividades": l.total_atividades,
            "grupos": [g.to_dict() for g in l.grupos]
        }
        
    divisoes = DivisaoController.listar_todas()
        
    return render_template('gestao/lojas.html', 
                         lojas=lojas, 
                         grupos=grupos, 
                         divisoes=divisoes,
                         total_atividades_geral=total_atividades,
                         lojas_json=json.dumps(lojas_detalhes))


@bp.route('/lojas/criar', methods=['POST'])
def criar_loja():
    data = request.form.to_dict()
    data['id_grupos'] = request.form.getlist('id_grupos')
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
    data['id_grupos'] = request.form.getlist('id_grupos')
    if 'qtd_pessoas' in data:
        data['qtd_pessoas'] = int(data['qtd_pessoas'])
    if 'ativa' in data:
        data['ativa'] = int(data['ativa'])
    LojaController.atualizar(id, data)
    return redirect(url_for('gestao.lojas'))


@bp.route('/atividades')
def atividades():
    atividades = AtividadeController.listar_todas()
    
    # Consolidação por categoria
    consolidado = {}
    for a in atividades:
        # Se a categoria for nula ou vazia, usamos 'Sem Categoria'
        cats = a.categoria.split(', ') if a.categoria else ['Sem Categoria']
        for cat in cats:
            if cat not in consolidado:
                consolidado[cat] = {
                    'categoria': cat,
                    'qtd_atividades': 0,
                    'uso_total': 0,
                    'duracao_total': 0
                }
            consolidado[cat]['qtd_atividades'] += 1
            consolidado[cat]['uso_total'] += len(a.checkpoint_tarefas)
            consolidado[cat]['duracao_total'] += (a.duracao or 0)
    
    # Converter para lista e ordenar por uso total decrescente
    consolidado_list = sorted(consolidado.values(), key=lambda x: x['uso_total'], reverse=True)
    
    return render_template('gestao/atividades.html', 
                         atividades=atividades, 
                         consolidado=consolidado_list)


@bp.route('/atividades/criar', methods=['POST'])
def criar_atividade():
    data = request.form.to_dict()
    categorias = request.form.getlist('categoria')
    if categorias:
        data['categoria'] = ", ".join(categorias)
    AtividadeController.criar(data)
    return redirect(url_for('gestao.atividades'))


@bp.route('/atividades/<int:id>/excluir', methods=['POST'])
def excluir_atividade(id):
    AtividadeController.excluir(id)
    return redirect(url_for('gestao.atividades'))


@bp.route('/atividades/<int:id>/editar', methods=['POST'])
def editar_atividade(id):
    data = request.form.to_dict()
    categorias = request.form.getlist('categoria')
    if categorias:
        data['categoria'] = ", ".join(categorias)
    else:
        data['categoria'] = ""  # Limpa categorias se nenhuma for selecionada
        
    AtividadeController.atualizar(id, data)
    return redirect(url_for('gestao.atividades'))