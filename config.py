"""Configuration centralisée de l'application."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-change-me")
    DATA_DIR = os.environ.get("DATA_DIR", os.path.join(BASE_DIR, "data"))

    # Règles de gestion (modifiables sans toucher au code métier)
    DUREE_MAX_HEURES = 2            # RG : durée max d'un créneau
    DELAI_MIN_HEURES = 24           # RG : réserver au moins 24 h à l'avance
    DELAI_MAX_JOURS = 14            # RG : au plus 14 jours à l'avance
    MAX_RESERVATIONS_ACTIVES = 3    # RG : quota par utilisateur
    EXPIRATION_HEURES = 48          # RG : une demande non traitée expire
    HEURE_OUVERTURE = 8
    HEURE_FERMETURE = 20


class TestConfig(Config):
    TESTING = True
