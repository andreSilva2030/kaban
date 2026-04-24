from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Board, Column, Task, Tag, Comment, History

bp = Blueprint('api', __name__, url_prefix='/api')


@bp.route('/boards', methods=['GET'])
def get_boards():
    boards = Board.query.all()
    return jsonify([b.to_dict() for b in boards])


@bp.route('/boards', methods=['POST'])
def create_board():
    data = request.get_json()
    board = Board(name=data.get('name', 'Novo Board'))
    db.session.add(board)
    db.session.commit()
    
    default_columns = ['To Do', 'Em Progresso', 'Concluído']
    for i, name in enumerate(default_columns):
        col = Column(board_id=board.id, name=name, position=i)
        db.session.add(col)
    db.session.commit()
    
    return jsonify(board.to_dict()), 201


@bp.route('/boards/<int:board_id>', methods=['GET'])
def get_board(board_id):
    board = Board.query.get_or_404(board_id)
    data = board.to_dict()
    data['columns'] = [col.to_dict() for col in board.columns.order_by(Column.position)]
    for col in data['columns']:
        col['tasks'] = sorted(col['tasks'], key=lambda t: t['position'])
    return jsonify(data)


@bp.route('/boards/<int:board_id>', methods=['PUT'])
def update_board(board_id):
    board = Board.query.get_or_404(board_id)
    data = request.get_json()
    board.name = data.get('name', board.name)
    db.session.commit()
    return jsonify(board.to_dict())


@bp.route('/boards/<int:board_id>', methods=['DELETE'])
def delete_board(board_id):
    board = Board.query.get_or_404(board_id)
    db.session.delete(board)
    db.session.commit()
    return jsonify({'success': True})


@bp.route('/boards/<int:board_id>/columns', methods=['POST'])
def create_column(board_id):
    data = request.get_json()
    max_pos = db.session.query(db.func.max(Column.position)).filter_by(board_id=board_id).scalar() or -1
    column = Column(board_id=board_id, name=data['name'], position=max_pos + 1)
    db.session.add(column)
    db.session.commit()
    return jsonify(column.to_dict()), 201


@bp.route('/columns/<int:column_id>', methods=['PUT'])
def update_column(column_id):
    column = Column.query.get_or_404(column_id)
    data = request.get_json()
    if 'name' in data:
        column.name = data['name']
    if 'position' in data:
        column.position = data['position']
    db.session.commit()
    return jsonify(column.to_dict())


@bp.route('/columns/<int:column_id>', methods=['DELETE'])
def delete_column(column_id):
    column = Column.query.get_or_404(column_id)
    db.session.delete(column)
    db.session.commit()
    return jsonify({'success': True})


@bp.route('/columns/<int:column_id>/tasks', methods=['POST'])
def create_task(column_id):
    data = request.get_json()
    max_pos = db.session.query(db.func.max(Task.position)).filter_by(column_id=column_id).scalar() or -1
    task = Task(
        column_id=column_id,
        title=data.get('title', 'Nova Tarefa'),
        description=data.get('description'),
        priority=data.get('priority', 'medium'),
        position=max_pos + 1
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = task.to_dict()
    data['comments'] = [c.to_dict() for c in task.comments.order_by(Comment.created_at)]
    data['history'] = [h.to_dict() for h in task.history.order_by(History.created_at)]
    return jsonify(data)


@bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    
    if 'title' in data and data['title'] != task.title:
        hist = History(task_id=task.id, action='update', field='title', old_value=task.title, new_value=data['title'])
        db.session.add(hist)
        task.title = data['title']
    
    if 'description' in data:
        task.description = data['description']
    
    if 'priority' in data and data['priority'] != task.priority:
        hist = History(task_id=task.id, action='update', field='priority', old_value=task.priority, new_value=data['priority'])
        db.session.add(hist)
        task.priority = data['priority']
    
    if 'column_id' in data and data['column_id'] != task.column_id:
        old_col = Column.query.get(task.column_id).name
        new_col = Column.query.get(data['column_id']).name
        hist = History(task_id=task.id, action='move', field='column', old_value=old_col, new_value=new_col)
        db.session.add(hist)
        task.column_id = data['column_id']
    
    if 'position' in data:
        task.position = data['position']
    
    db.session.commit()
    return jsonify(task.to_dict())


@bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'success': True})


@bp.route('/tasks/<int:task_id>/tags', methods=['POST'])
def add_task_tag(task_id):
    data = request.get_json()
    task = Task.query.get_or_404(task_id)
    tag = Tag.query.get(data['tag_id'])
    if tag and tag not in task.tags:
        task.tags.append(tag)
        db.session.commit()
    return jsonify(task.to_dict())


@bp.route('/tasks/<int:task_id>/tags/<int:tag_id>', methods=['DELETE'])
def remove_task_tag(task_id, tag_id):
    task = Task.query.get_or_404(task_id)
    tag = Tag.query.get(tag_id)
    if tag and tag in task.tags:
        task.tags.remove(tag)
        db.session.commit()
    return jsonify(task.to_dict())


@bp.route('/tasks/<int:task_id>/comments', methods=['GET'])
def get_comments(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify([c.to_dict() for c in task.comments.order_by(Comment.created_at)])


@bp.route('/tasks/<int:task_id>/comments', methods=['POST'])
def create_comment(task_id):
    data = request.get_json()
    comment = Comment(task_id=task_id, content=data['content'])
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment.to_dict()), 201


@bp.route('/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'success': True})


@bp.route('/tasks/<int:task_id>/history', methods=['GET'])
def get_history(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify([h.to_dict() for h in task.history.order_by(History.created_at.desc())])


@bp.route('/tags', methods=['GET'])
def get_tags():
    tags = Tag.query.all()
    return jsonify([t.to_dict() for t in tags])


@bp.route('/tags', methods=['POST'])
def create_tag():
    data = request.get_json()
    tag = Tag(name=data['name'], color=data.get('color', '#6c757d'))
    db.session.add(tag)
    db.session.commit()
    return jsonify(tag.to_dict()), 201


@bp.route('/tags/<int:tag_id>', methods=['PUT'])
def update_tag(tag_id):
    tag = Tag.query.get_or_404(tag_id)
    data = request.get_json()
    tag.name = data.get('name', tag.name)
    tag.color = data.get('color', tag.color)
    db.session.commit()
    return jsonify(tag.to_dict())


@bp.route('/tags/<int:tag_id>', methods=['DELETE'])
def delete_tag(tag_id):
    tag = Tag.query.get_or_404(tag_id)
    db.session.delete(tag)
    db.session.commit()
    return jsonify({'success': True})


@bp.route('/tasks/reorder', methods=['POST'])
def reorder_tasks():
    data = request.get_json()
    tasks = data.get('tasks', [])
    for item in tasks:
        task = Task.query.get(item['id'])
        if task:
            task.column_id = item['column_id']
            task.position = item['position']
    db.session.commit()
    return jsonify({'success': True})