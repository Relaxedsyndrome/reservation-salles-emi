from app.models import Notification
from app.repositories.csv_repository import CsvRepository


class NotificationRepository(CsvRepository):
    FILENAME = "notifications.csv"
    MODEL = Notification

    def find_par_utilisateur(self, utilisateur_id):
        return sorted(self.find_by(utilisateur_id=utilisateur_id),
                      key=lambda n: n.cree_le, reverse=True)
