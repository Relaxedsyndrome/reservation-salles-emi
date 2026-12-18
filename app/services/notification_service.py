from datetime import datetime

from app.models import Notification


class NotificationService:
    """Notifications internes. Pour ajouter l'email : étendre notifier()."""

    def __init__(self, notifications):
        self.notifications = notifications

    def notifier(self, utilisateur_id, message):
        n = Notification(id=self.notifications.next_id(), utilisateur_id=utilisateur_id,
                         message=message, cree_le=datetime.now())
        return self.notifications.save(n)

    def lister(self, utilisateur_id):
        return self.notifications.find_par_utilisateur(utilisateur_id)

    def non_lues(self, utilisateur_id):
        return sum(1 for n in self.lister(utilisateur_id) if not n.lue)

    def tout_marquer_lu(self, utilisateur_id):
        for n in self.lister(utilisateur_id):
            if not n.lue:
                n.lue = True
                self.notifications.save(n)
