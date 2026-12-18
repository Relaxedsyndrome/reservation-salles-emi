from datetime import date, timedelta

from flask import Blueprint, redirect, render_template, request, url_for

from app.models import TypeSalle
from app.utils.decorators import login_requis
from app.utils.helpers import parse_date, service

bp = Blueprint("disponibilites", __name__)


@bp.route("/")
def accueil():
    return redirect(url_for("disponibilites.index"))


@bp.route("/disponibilites")
@login_requis
def index():
    jour = parse_date(request.args["date"]) if request.args.get("date") else date.today() + timedelta(days=1)
    salles = service("salles").filtrer(
        type_=request.args.get("type") or None,
        capacite_min=request.args.get("capacite") or 0,
        equipement=request.args.get("equipement") or None,
    )
    creneaux, grille = service("reservations").grille_disponibilites(jour, salles)
    return render_template("disponibilites.html", jour=jour, salles=salles,
                           creneaux=creneaux, grille=grille, types=list(TypeSalle),
                           filtres=request.args)
