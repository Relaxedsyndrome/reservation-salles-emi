from app.models import Salle
from app.repositories.csv_repository import CsvRepository


class SalleRepository(CsvRepository):
    FILENAME = "salles.csv"
    MODEL = Salle

    def find_actives(self):
        return [s for s in self.find_all() if s.active]
