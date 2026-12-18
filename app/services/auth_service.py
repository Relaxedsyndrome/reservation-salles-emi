from werkzeug.security import check_password_hash, generate_password_hash

from app.models import Utilisateur, Role
from app.services.exceptions import ErreurMetier


class AuthService:
    def __init__(self, utilisateurs):
        self.utilisateurs = utilisateurs

    def authentifier(self, email, mot_de_passe):
        u = self.utilisateurs.find_by_email(email)
        if not u or not u.actif or not check_password_hash(u.mot_de_passe_hash, mot_de_passe):
            raise ErreurMetier("Email ou mot de passe incorrect.")
        return u

    def get(self, utilisateur_id):
        return self.utilisateurs.find_by_id(utilisateur_id)

    def creer_compte(self, nom, prenom, email, mot_de_passe, role: Role, club=""):
        if self.utilisateurs.find_by_email(email):
            raise ErreurMetier("Un compte existe déjà avec cet email.")
        u = Utilisateur(
            id=self.utilisateurs.next_id(), nom=nom, prenom=prenom,
            email=email.strip().lower(),
            mot_de_passe_hash=generate_password_hash(mot_de_passe),
            role=role, club=club,
        )
        return self.utilisateurs.save(u)
