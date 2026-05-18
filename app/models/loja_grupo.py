from app.extensions import db

loja_grupo = db.Table('loja_grupo',
    db.Column('id_loja', db.Integer, db.ForeignKey('lojas.id_loja'), primary_key=True),
    db.Column('id_grupo', db.Integer, db.ForeignKey('grupos_trabalho.id_grupo'), primary_key=True)
)
