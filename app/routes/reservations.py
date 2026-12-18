from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.services import ErreurMetier
from app.utils.decorators import login_requis
from app.utils.helpers import parse_datetime, service

bp = Blueprint("reservations", __name__, url_prefix="/reservations")


@bp.route("/nouvelle", methods=["GET", "POST"])
@login_requis
def nouvelle():
    f = request.form if request.method == "POST" else request.args
    if request.method == "POST":
        try:
            service("reservations").soumettre(
                g.user, int(f["salle_id"]),
                parse_datetime(f["date"], f["debut"]), parse_datetime(f["date"], f["fin"]),
                f.get("motif", ""), int(f.get("participants") or 0),
            )
        except (ErreurMetier, ValueError, KeyError) as e:
            flash(str(e) if isinstance(e, ErreurMetier) else "Formulaire incomplet ou invalide.", "error")
        else:
            flash("Demande envoyée.", "success")
            return redirect(url_for("reservations.mes_reservations"))
    return render_template("nouvelle_demande.html", salles=service("salles").lister(True), f=f)


@bp.route("/mes")
@login_requis
def mes_reservations():
    resas = service("reservations").historique(g.user.id)
    salles = {s.id: s for s in service("salles").lister()}
    return render_template("mes_reservations.html", resas=resas, salles=salles)


@bp.route("/<int:rid>/annuler", methods=["POST"])
@login_requis
def annuler(rid):
    try:
        service("reservations").annuler(g.user, rid)
        flash("Réservation annulée.", "success")
    except ErreurMetier as e:
        flash(str(e), "error")
    return redirect(request.referrer or url_for("reservations.mes_reservations"))


@bp.route("/notifications")
@login_requis
def notifications():
    notifs = service("notifications").lister(g.user.id)
    service("notifications").tout_marquer_lu(g.user.id)
    return render_template("notifications.html", notifs=notifs)
