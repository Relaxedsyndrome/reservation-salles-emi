from app.models import Salle, TypeSalle
from app.services.exceptions import ErreurMetier


class SalleService:
    def __init__(self, salles):
        self.salles = salles

    def lister(self, actives_seulement=False):
        return self.salles.find_actives() if actives_seulement else self.salles.find_all()

    def get(self, salle_id):
        s = self.salles.find_by_id(salle_id)
        if not s:
            raise ErreurMetier("Salle introuvable.")
        return s

    def filtrer(self, type_=None, capacite_min=0, equipement=None):
        res = self.salles.find_actives()
        if type_:
            res = [s for s in res if s.type == TypeSalle(type_)]
        if capacite_min:
            res = [s for s in res if s.capacite >= int(capacite_min)]
        if equipement:
            e = equipement.lower()
            res = [s for s in res if any(e in x.lower() for x in s.equipements)]
        return res

    def enregistrer(self, nom, type_, capacite, equipements, active=True, salle_id=None):
        if not nom or int(capacite) <= 0:
            raise ErreurMetier("Nom et capacité (> 0) obligatoires.")
        salle = Salle(
            id=int(salle_id) if salle_id else self.salles.next_id(),
            nom=nom.strip(), type=TypeSalle(type_), capacite=int(capacite),
            equipements=[e.strip() for e in equipements.split(",") if e.strip()],
            active=active,
        )
        return self.salles.save(salle)
