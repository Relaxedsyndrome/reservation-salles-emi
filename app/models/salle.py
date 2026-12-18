from dataclasses import dataclass, field

from app.models.base import CsvModel
from app.models.enums import TypeSalle


@dataclass
class Salle(CsvModel):
    id: int
    nom: str
    type: TypeSalle
    capacite: int
    equipements: list = field(default_factory=list)
    active: bool = True

    @classmethod
    def _parse(cls, name, value):
        if name in ("id", "capacite"):
            return int(value)
        if name == "type":
            return TypeSalle(value)
        if name == "equipements":
            return [e for e in value.split(";") if e]
        if name == "active":
            return value != "0"
        return value
