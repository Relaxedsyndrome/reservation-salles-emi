"""Repository générique sur fichier CSV.

Nouvelle entité = un modèle (dataclass CsvModel) + une sous-classe de
CsvRepository qui fixe FILENAME et MODEL. Le CRUD est hérité.
"""
import csv
import os
import threading
from dataclasses import fields


class CsvRepository:
    FILENAME = ""
    MODEL = None
    _lock = threading.Lock()

    def __init__(self, data_dir: str):
        self.path = os.path.join(data_dir, self.FILENAME)
        self.columns = [f.name for f in fields(self.MODEL)]
        os.makedirs(data_dir, exist_ok=True)
        if not os.path.exists(self.path):
            self._write_rows([])

    # --- bas niveau -------------------------------------------------
    def _read_rows(self):
        with open(self.path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def _write_rows(self, rows):
        tmp = self.path + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.columns)
            w.writeheader()
            w.writerows(rows)
        os.replace(tmp, self.path)  # écriture atomique

    # --- CRUD -------------------------------------------------------
    def find_all(self):
        return [self.MODEL.from_row(r) for r in self._read_rows()]

    def find_by_id(self, id_):
        return next((o for o in self.find_all() if o.id == int(id_)), None)

    def find_by(self, **criteres):
        return [o for o in self.find_all()
                if all(getattr(o, k) == v for k, v in criteres.items())]

    def next_id(self):
        return max((o.id for o in self.find_all()), default=0) + 1

    def save(self, obj):
        """Insère ou met à jour (selon l'id)."""
        with self._lock:
            objs = self.find_all()
            idx = next((i for i, o in enumerate(objs) if o.id == obj.id), None)
            if idx is None:
                objs.append(obj)
            else:
                objs[idx] = obj
            self._write_rows([o.to_row() for o in objs])
        return obj

    def delete(self, id_):
        with self._lock:
            objs = [o for o in self.find_all() if o.id != int(id_)]
            self._write_rows([o.to_row() for o in objs])
