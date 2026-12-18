"""Données de démonstration (comptes + salles).

Appelé automatiquement au démarrage si aucun utilisateur n'existe,
et par scripts/init_data.py pour tout réinitialiser.
"""
from app.models import Role

COMPTES = [
    ("Admin", "EMI", "admin@emi.ac.ma", "admin123", Role.ADMIN, ""),
    ("Alaoui", "Karim", "enseignant@emi.ac.ma", "prof123", Role.ENSEIGNANT, ""),
    ("Labib", "Amine", "etudiant@emi.ac.ma", "etud123", Role.MEMBRE_CLUB, "Club Robotique"),
]
SALLES = [
    ("Amphi A", "AMPHI", 250, "Projecteur, Sono"),
    ("Salle TD 12", "SALLE_TD", 40, "Projecteur"),
    ("Salle TP 3", "SALLE_TP", 24, "24 postes, Projecteur"),
    ("Salle réunion 1", "SALLE_REUNION", 12, "Écran, Visio"),
    ("Salle TD 14", "SALLE_TD", 40, "Tableau"),
]


def seed(auth_service, salle_service):
    for c in COMPTES:
        auth_service.creer_compte(*c)
    if not salle_service.lister():
        for s in SALLES:
            salle_service.enregistrer(*s)
