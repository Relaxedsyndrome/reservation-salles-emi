"""Cœur métier : demande, validation, refus, annulation, expiration."""
from datetime import datetime, timedelta

from app.models import Reservation, StatutReservation as S
from app.services.exceptions import ErreurMetier


class ReservationService:
    def __init__(self, reservations, salles, utilisateurs, notifications, regles):
        self.reservations = reservations
        self.salles = salles
        self.utilisateurs = utilisateurs
        self.notif = notifications
        self.regles = regles

    # ---------- consultation ----------
    def grille_disponibilites(self, jour, salles):
        """Retourne {salle_id: {(h_debut, h_fin): statut|None}} pour un jour."""
        h0, h1 = self.regles.heure_ouverture, self.regles.heure_fermeture
        step = self.regles.duree_max_heures
        creneaux = [(h, min(h + step, h1)) for h in range(h0, h1, step)]
        grille = {}
        for salle in salles:
            occupees = self.reservations.find_actives_par_salle(salle.id)
            ligne = {}
            for a, b in creneaux:
                d = datetime.combine(jour, datetime.min.time()) + timedelta(hours=a)
                f = datetime.combine(jour, datetime.min.time()) + timedelta(hours=b)
                r = next((r for r in occupees if r.chevauche(d, f)), None)
                ligne[(a, b)] = r.statut if r else None
            grille[salle.id] = ligne
        return creneaux, grille

    def historique(self, utilisateur_id):
        self.expirer_demandes()
        return self.reservations.find_par_utilisateur(utilisateur_id)

    def en_attente(self):
        self.expirer_demandes()
        return self.reservations.find_en_attente()

    def conflits(self, reservation):
        return [r for r in self.reservations.find_actives_par_salle(reservation.salle_id)
                if r.id != reservation.id and r.chevauche(reservation.debut, reservation.fin)]

    # ---------- demandeur ----------
    def soumettre(self, utilisateur, salle_id, debut, fin, motif, participants, maintenant=None):
        salle = self.salles.find_by_id(salle_id)
        if not salle:
            raise ErreurMetier("Salle introuvable.")
        if not motif.strip():
            raise ErreurMetier("Le motif est obligatoire.")
        nb_actives = sum(1 for r in self.reservations.find_by(utilisateur_id=utilisateur.id)
                         if r.est_active)
        self.regles.verifier(debut, fin, salle, participants, nb_actives, maintenant)

        if any(r.statut == S.VALIDEE and r.chevauche(debut, fin)
               for r in self.reservations.find_actives_par_salle(salle.id)):
            raise ErreurMetier("Ce créneau est déjà réservé.")

        statut = S.VALIDEE if utilisateur.validation_automatique else S.EN_ATTENTE
        r = Reservation(id=self.reservations.next_id(), utilisateur_id=utilisateur.id,
                        salle_id=salle.id, debut=debut, fin=fin, motif=motif.strip(),
                        participants=participants, statut=statut,
                        cree_le=maintenant or datetime.now())
        self.reservations.save(r)
        if statut == S.VALIDEE:
            self._refuser_conflits(r)
        self.notif.notifier(utilisateur.id,
                            f"Demande #{r.id} ({salle.nom}) : {statut.value.replace('_', ' ').lower()}.")
        return r

    def annuler(self, utilisateur, reservation_id):
        r = self._get(reservation_id)
        if r.utilisateur_id != utilisateur.id and not utilisateur.est_admin:
            raise ErreurMetier("Action non autorisée.")
        if not r.est_active:
            raise ErreurMetier("Cette réservation ne peut plus être annulée.")
        r.statut = S.ANNULEE
        self.reservations.save(r)
        if utilisateur.id != r.utilisateur_id:
            self.notif.notifier(r.utilisateur_id, f"Votre réservation #{r.id} a été annulée par l'administration.")
        return r

    # ---------- administrateur ----------
    def valider(self, reservation_id):
        r = self._get(reservation_id)
        if r.statut != S.EN_ATTENTE:
            raise ErreurMetier("Seules les demandes en attente peuvent être validées.")
        r.statut = S.VALIDEE
        self.reservations.save(r)
        self.notif.notifier(r.utilisateur_id, f"Votre demande #{r.id} a été validée.")
        self._refuser_conflits(r)
        return r

    def refuser(self, reservation_id, motif_refus):
        if not motif_refus.strip():
            raise ErreurMetier("Le motif de refus est obligatoire.")
        r = self._get(reservation_id)
        if r.statut != S.EN_ATTENTE:
            raise ErreurMetier("Seules les demandes en attente peuvent être refusées.")
        r.statut, r.motif_refus = S.REFUSEE, motif_refus.strip()
        self.reservations.save(r)
        self.notif.notifier(r.utilisateur_id, f"Votre demande #{r.id} a été refusée : {r.motif_refus}")
        return r

    # ---------- automatismes ----------
    def expirer_demandes(self, maintenant=None):
        """Appelé à chaque consultation (peut être branché sur un cron plus tard)."""
        maintenant = maintenant or datetime.now()
        limite = timedelta(hours=self.regles.expiration_heures)
        n = 0
        for r in self.reservations.find_by(statut=S.EN_ATTENTE):
            if maintenant - r.cree_le > limite or r.debut <= maintenant:
                r.statut = S.EXPIREE
                self.reservations.save(r)
                self.notif.notifier(r.utilisateur_id, f"Votre demande #{r.id} a expiré.")
                n += 1
        return n

    def _refuser_conflits(self, validee):
        for c in self.conflits(validee):
            if c.statut == S.EN_ATTENTE:
                c.statut, c.motif_refus = S.REFUSEE, "Créneau attribué à une autre demande."
                self.reservations.save(c)
                self.notif.notifier(c.utilisateur_id,
                                    f"Votre demande #{c.id} a été refusée : créneau déjà attribué.")

    def _get(self, reservation_id):
        r = self.reservations.find_by_id(reservation_id)
        if not r:
            raise ErreurMetier("Réservation introuvable.")
        return r
