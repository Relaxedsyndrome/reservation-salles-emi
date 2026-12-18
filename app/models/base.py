"""Classe de base : conversion modèle <-> ligne CSV.

Chaque modèle déclare FIELDS (ordre des colonnes) et peut surcharger
_parse() pour convertir les types à la lecture.
"""
from dataclasses import asdict, fields
from datetime import datetime
from enum import Enum

DT_FMT = "%Y-%m-%d %H:%M"


class CsvModel:
    FIELDS: list = []

    def to_row(self) -> dict:
        row = {}
        for k, v in asdict(self).items():
            if isinstance(v, Enum):
                v = v.value
            elif isinstance(v, datetime):
                v = v.strftime(DT_FMT)
            elif isinstance(v, bool):
                v = "1" if v else "0"
            elif isinstance(v, list):
                v = ";".join(v)
            row[k] = "" if v is None else str(v)
        return row

    @classmethod
    def from_row(cls, row: dict):
        kwargs = {f.name: cls._parse(f.name, row.get(f.name, "")) for f in fields(cls)}
        return cls(**kwargs)

    @classmethod
    def _parse(cls, name, value):
        return value


def parse_dt(value):
    return datetime.strptime(value, DT_FMT) if value else None
