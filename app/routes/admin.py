from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.models import TypeSalle
from app.services import ErreurMetier
from app.utils.decorators import admin_requis
from app.utils.helpers import service

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/demandes")
@admin_requis
def demandes():
    rs = service("reservations")
    attente = rs.en_attente()
    salles = {s.id: s for s in service("salles").lister()}
    users = {r.utilisateur_id: service("auth").get(r.utilisateur_id) for r in attente}
    conflits = {r.id: bool(rs.conflits(r)) for r in attente}
    return render_template("admin/demandes.html", demandes=attente, salles=salles,
                           users=users, conflits=conflits)


@bp.route("/demandes/<int:rid>/valider", methods=["POST"])
@admin_requis
def valider(rid):
    return _action(lambda: service("reservations").valider(rid), "Demande validée.")


@bp.route("/demandes/<int:rid>/refuser", methods=["POST"])
@admin_requis
def refuser(rid):
    return _action(lambda: service("reservations").refuser(rid, request.form.get("motif", "")),
                   "Demande refusée.")


@bp.route("/salles", methods=["GET", "POST"])
@admin_requis
def salles():
    ss = service("salles")
    if request.method == "POST":
        f = request.form
        try:
            ss.enregistrer(f["nom"], f["type"], f["capacite"], f.get("equipements", ""),
                           active="active" in f, salle_id=f.get("id") or None)
            flash("Salle enregistrée.", "success")
            return redirect(url_for("admin.salles"))
        except (ErreurMetier, ValueError) as e:
            flash(str(e), "error")
    edit = ss.get(request.args["edit"]) if request.args.get("edit") else None
    return render_template("admin/salles.html", salles=ss.lister(), edit=edit, types=list(TypeSalle))


def _action(fn, ok):
    try:
        fn()
        flash(ok, "success")
    except ErreurMetier as e:
        flash(str(e), "error")
    return redirect(url_for("admin.demandes"))
