from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.services import ErreurMetier
from app.utils.helpers import service

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            u = service("auth").authentifier(request.form["email"], request.form["mot_de_passe"])
        except ErreurMetier as e:
            flash(str(e), "error")
        else:
            session.clear()
            session["user_id"] = u.id
            return redirect(url_for("admin.demandes" if u.est_admin else "disponibilites.index"))
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
