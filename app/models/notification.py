from dataclasses import dataclass
from datetime import datetime

from app.models.base import CsvModel, parse_dt


@dataclass
class Notification(CsvModel):
    id: int
    utilisateur_id: int
    message: str
    cree_le: datetime
    lue: bool = False

    @classmethod
    def _parse(cls, name, value):
        if name in ("id", "utilisateur_id"):
            return int(value)
        if name == "cree_le":
            return parse_dt(value)
        if name == "lue":
            return value == "1"
        return value
