"""Enregistrement des blueprints. Nouvelle fonctionnalité = ajouter ici."""
from flask import g, session

from app.routes.auth import bp as auth_bp
from app.routes.disponibilites import bp as dispo_bp
from app.routes.reservations import bp as resa_bp
from app.routes.admin import bp as admin_bp
from app.utils.helpers import service

BLUEPRINTS = [auth_bp, dispo_bp, resa_bp, admin_bp]


def register_blueprints(app):
    for bp in BLUEPRINTS:
        app.register_blueprint(bp)

    @app.before_request
    def charger_utilisateur():
        uid = session.get("user_id")
        g.user = service("auth").get(uid) if uid else None

    @app.context_processor
    def injecter():
        nb = service("notifications").non_lues(g.user.id) if g.get("user") else 0
        return {"current_user": g.get("user"), "nb_notifs": nb}
