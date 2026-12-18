from functools import wraps

from flask import flash, g, redirect, url_for


def login_requis(vue):
    @wraps(vue)
    def wrapper(*a, **kw):
        if g.get("user") is None:
            return redirect(url_for("auth.login"))
        return vue(*a, **kw)
    return wrapper


def admin_requis(vue):
    @wraps(vue)
    @login_requis
    def wrapper(*a, **kw):
        if not g.user.est_admin:
            flash("Accès réservé à l'administration.", "error")
            return redirect(url_for("disponibilites.index"))
        return vue(*a, **kw)
    return wrapper
