import os
import sys
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.repositories import (NotificationRepository, ReservationRepository,  # noqa: E402
                              SalleRepository, UtilisateurRepository)
from app.services import AuthService, NotificationService, ReservationService, SalleService  # noqa: E402
from app.services.regles import ReglesReservation  # noqa: E402
from app.models import Role  # noqa: E402


@pytest.fixture
def ctx(tmp_path):
    d = str(tmp_path)
    users, salles = UtilisateurRepository(d), SalleRepository(d)
    auth, ss = AuthService(users), SalleService(salles)
    notif = NotificationService(NotificationRepository(d))
    rs = ReservationService(ReservationRepository(d), salles, users, notif, ReglesReservation())
    etu = auth.creer_compte("A", "Etu", "e@x.ma", "p", Role.ETUDIANT)
    etu2 = auth.creer_compte("B", "Etu", "e2@x.ma", "p", Role.ETUDIANT)
    prof = auth.creer_compte("P", "Prof", "p@x.ma", "p", Role.ENSEIGNANT)
    salle = ss.enregistrer("TD 1", "SALLE_TD", 30, "Projecteur")
    now = datetime(2026, 12, 14, 9, 0)
    demain10 = (now + timedelta(days=2)).replace(hour=10)
    return dict(rs=rs, etu=etu, etu2=etu2, prof=prof, salle=salle, now=now, d=demain10, notif=notif)
