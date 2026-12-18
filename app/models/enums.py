from enum import Enum


class Role(str, Enum):
    ETUDIANT = "ETUDIANT"
    MEMBRE_CLUB = "MEMBRE_CLUB"
    ENSEIGNANT = "ENSEIGNANT"
    ADMIN = "ADMIN"


class TypeSalle(str, Enum):
    AMPHI = "AMPHI"
    SALLE_TD = "SALLE_TD"
    SALLE_TP = "SALLE_TP"
    SALLE_REUNION = "SALLE_REUNION"


class StatutReservation(str, Enum):
    EN_ATTENTE = "EN_ATTENTE"
    VALIDEE = "VALIDEE"
    REFUSEE = "REFUSEE"
    EXPIREE = "EXPIREE"
    ANNULEE = "ANNULEE"

    @classmethod
    def actifs(cls):
        """Statuts qui occupent un créneau."""
        return {cls.EN_ATTENTE, cls.VALIDEE}
