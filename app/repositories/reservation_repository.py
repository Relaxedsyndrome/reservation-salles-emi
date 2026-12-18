from app.models import Reservation, StatutReservation
from app.repositories.csv_repository import CsvRepository


class ReservationRepository(CsvRepository):
    FILENAME = "reservations.csv"
    MODEL = Reservation

    def find_actives_par_salle(self, salle_id):
        return [r for r in self.find_all() if r.salle_id == salle_id and r.est_active]

    def find_par_utilisateur(self, utilisateur_id):
        return sorted(self.find_by(utilisateur_id=utilisateur_id),
                      key=lambda r: r.debut, reverse=True)

    def find_en_attente(self):
        return sorted(self.find_by(statut=StatutReservation.EN_ATTENTE),
                      key=lambda r: r.cree_le)
