from app.models import Utilisateur
from app.repositories.csv_repository import CsvRepository


class UtilisateurRepository(CsvRepository):
    FILENAME = "utilisateurs.csv"
    MODEL = Utilisateur

    def find_by_email(self, email):
        email = email.strip().lower()
        return next((u for u in self.find_all() if u.email.lower() == email), None)
