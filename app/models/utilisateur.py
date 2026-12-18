from dataclasses import dataclass

from app.models.base import CsvModel
from app.models.enums import Role


@dataclass
class Utilisateur(CsvModel):
    id: int
    nom: str
    prenom: str
    email: str
    mot_de_passe_hash: str
    role: Role
    club: str = ""
    actif: bool = True

    @classmethod
    def _parse(cls, name, value):
        if name == "id":
            return int(value)
        if name == "role":
            return Role(value)
        if name == "actif":
            return value != "0"
        return value

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @property
    def est_admin(self):
        return self.role == Role.ADMIN

    @property
    def validation_automatique(self):
        """Les enseignants voient leurs demandes validées directement."""
        return self.role == Role.ENSEIGNANT
