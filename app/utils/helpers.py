from datetime import datetime

from flask import current_app


def service(nom):
    """Raccourci : service('reservations')."""
    return current_app.extensions["services"][nom]


def parse_date(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def parse_datetime(date_str, heure_str):
    return datetime.strptime(f"{date_str} {heure_str}", "%Y-%m-%d %H:%M")
