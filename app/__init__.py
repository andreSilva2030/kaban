import os
from flask import Flask
from app.config import Config
from app.extensions import db, migrate


def create_app(config_class=Config):
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    app = Flask(__name__, template_folder=os.path.join(base_dir, 'templates'),
              static_folder=os.path.join(base_dir, 'static'))
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.routes import web
    from app.routes.gestao import bp as gestao_bp
    app.register_blueprint(web.bp)
    app.register_blueprint(gestao_bp)

    return app