"""Fabrique d'application Flask.

Pour ajouter une fonctionnalité : créer un blueprint dans app/routes/,
puis l'ajouter à la liste BLUEPRINTS de app/routes/__init__.py.
"""
from flask import Flask

from config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    from app.extensions import init_extensions
    init_extensions(app)

    from app.routes import register_blueprints
    register_blueprints(app)

    return app
