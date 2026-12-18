from dataclasses import dataclass
from datetime import datetime

from app.models.base import CsvModel, parse_dt
from app.models.enums import StatutReservation


@dataclass
class Reservation(CsvModel):
    id: int
    utilisateur_id: int
    salle_id: int
    debut: datetime
    fin: datetime
    motif: str
    participants: int
    statut: StatutReservation
    cree_le: datetime
    motif_refus: str = ""

    @classmethod
    def _parse(cls, name, value):
        if name in ("id", "utilisateur_id", "salle_id", "participants"):
            return int(value)
        if name in ("debut", "fin", "cree_le"):
            return parse_dt(value)
        if name == "statut":
            return StatutReservation(value)
        return value

    def chevauche(self, debut: datetime, fin: datetime) -> bool:
        return self.debut < fin and debut < self.fin

    @property
    def est_active(self):
        return self.statut in StatutReservation.actifs()
