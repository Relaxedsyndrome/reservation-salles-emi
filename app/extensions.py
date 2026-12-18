"""Instanciation des repositories et services (injection de dépendances simple).

Les routes récupèrent les services via `current_app.extensions["services"]`.
Changer de stockage (CSV -> SQLite...) = changer uniquement ce fichier.
"""
from app.repositories import (
    UtilisateurRepository, SalleRepository,
    ReservationRepository, NotificationRepository,
)
from app.services import (
    AuthService, SalleService, ReservationService, NotificationService,
)
from app.services.regles import ReglesReservation


def init_extensions(app):
    data_dir = app.config["DATA_DIR"]
    repos = {
        "utilisateurs": UtilisateurRepository(data_dir),
        "salles": SalleRepository(data_dir),
        "reservations": ReservationRepository(data_dir),
        "notifications": NotificationRepository(data_dir),
    }
    notif = NotificationService(repos["notifications"])
    regles = ReglesReservation.depuis_config(app.config)
    app.extensions["services"] = {
        "auth": AuthService(repos["utilisateurs"]),
        "salles": SalleService(repos["salles"]),
        "notifications": notif,
        "reservations": ReservationService(
            repos["reservations"], repos["salles"], repos["utilisateurs"], notif, regles
        ),
    }

    # Premier lancement : créer les comptes et salles de démonstration
    if not repos["utilisateurs"].find_all():
        from app.seed import seed
        services = app.extensions["services"]
        seed(services["auth"], services["salles"])
