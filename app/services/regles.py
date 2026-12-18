"""Règles de gestion des réservations, isolées pour être testées et étendues.

Ajouter une règle = ajouter une méthode verifier_xxx et l'appeler dans verifier().
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.services.exceptions import ErreurMetier


@dataclass
class ReglesReservation:
    duree_max_heures: int = 2
    delai_min_heures: int = 24
    delai_max_jours: int = 14
    max_actives: int = 3
    expiration_heures: int = 48
    heure_ouverture: int = 8
    heure_fermeture: int = 20

    @classmethod
    def depuis_config(cls, c):
        return cls(c["DUREE_MAX_HEURES"], c["DELAI_MIN_HEURES"], c["DELAI_MAX_JOURS"],
                   c["MAX_RESERVATIONS_ACTIVES"], c["EXPIRATION_HEURES"],
                   c["HEURE_OUVERTURE"], c["HEURE_FERMETURE"])

    def verifier(self, debut, fin, salle, participants, nb_actives, maintenant=None):
        maintenant = maintenant or datetime.now()
        self.verifier_creneau(debut, fin)
        self.verifier_delai(debut, maintenant)
        self.verifier_capacite(salle, participants)
        self.verifier_quota(nb_actives)

    def verifier_creneau(self, debut, fin):
        if fin <= debut:
            raise ErreurMetier("L'heure de fin doit être après l'heure de début.")
        if debut.date() != fin.date():
            raise ErreurMetier("Une réservation doit tenir sur une seule journée.")
        if fin - debut > timedelta(hours=self.duree_max_heures):
            raise ErreurMetier(f"Durée maximale : {self.duree_max_heures} h.")
        if debut.hour < self.heure_ouverture or (fin.hour, fin.minute) > (self.heure_fermeture, 0):
            raise ErreurMetier(
                f"Créneau hors horaires ({self.heure_ouverture} h – {self.heure_fermeture} h).")

    def verifier_delai(self, debut, maintenant):
        if debut < maintenant + timedelta(hours=self.delai_min_heures):
            raise ErreurMetier(f"Réservez au moins {self.delai_min_heures} h à l'avance.")
        if debut > maintenant + timedelta(days=self.delai_max_jours):
            raise ErreurMetier(f"Réservation possible au plus {self.delai_max_jours} jours à l'avance.")

    def verifier_capacite(self, salle, participants):
        if not salle.active:
            raise ErreurMetier("Cette salle n'est pas réservable.")
        if participants <= 0 or participants > salle.capacite:
            raise ErreurMetier(f"Nombre de participants invalide (capacité : {salle.capacite}).")

    def verifier_quota(self, nb_actives):
        if nb_actives >= self.max_actives:
            raise ErreurMetier(f"Maximum {self.max_actives} réservations actives.")
