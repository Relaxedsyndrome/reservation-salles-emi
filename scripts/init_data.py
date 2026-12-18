"""Réinitialise data/ avec les données de démonstration (efface tout).

Usage : python scripts/init_data.py
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config  # noqa: E402
from app.repositories import SalleRepository, UtilisateurRepository  # noqa: E402
from app.seed import COMPTES, seed  # noqa: E402
from app.services import AuthService, SalleService  # noqa: E402


def main(data_dir=Config.DATA_DIR):
    for f in os.listdir(data_dir) if os.path.isdir(data_dir) else []:
        if f.endswith(".csv"):
            os.remove(os.path.join(data_dir, f))
    seed(AuthService(UtilisateurRepository(data_dir)), SalleService(SalleRepository(data_dir)))
    print(f"Données réinitialisées dans {data_dir}")
    for c in COMPTES:
        print(f"  {c[4].value:<12} {c[2]} / {c[3]}")


if __name__ == "__main__":
    main()
