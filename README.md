# Application de réservation de salles — EMI

Base de l'application (MVP) : consulter les disponibilités, faire une demande, valider ou refuser
une demande, gérer les salles. Stockage en fichiers CSV.

Binôme : Mohamed Amine Labib, Ibrahim Benhassan · Encadrante : Pr. Asmae Retbi

## Lancer le projet

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
# (optionnel) python scripts/init_data.py  -> remet les données de démo à zéro
python run.py                       # http://127.0.0.1:5000
pytest                              # tests des règles métier
```

Comptes de démo :

| Rôle | Email | Mot de passe |
|---|---|---|
| Administrateur | admin@emi.ac.ma | admin123 |
| Enseignant | enseignant@emi.ac.ma | prof123 |
| Membre de club | etudiant@emi.ac.ma | etud123 |

## Fonctionnalités en place

- Authentification par rôle (redirection admin / utilisateur)
- Grille des disponibilités par jour, avec filtres (type, capacité, équipement)
- Demande de réservation avec contrôle des règles de gestion (durée, délai, capacité, quota, chevauchement)
- Validation automatique pour les enseignants
- Validation / refus (avec motif obligatoire) par l'administrateur ; la validation refuse automatiquement les demandes en conflit
- Annulation, historique « Mes réservations »
- Expiration automatique des demandes non traitées après 48 h
- Notifications internes
- Gestion des salles (ajout, modification, activation)

## Architecture

```
config.py                 Paramètres + règles de gestion (durée max, quota…)
run.py                    Point d'entrée
app/
  __init__.py             create_app() (application factory)
  extensions.py           Câblage repositories -> services
  models/                 Entités (dataclasses) : Utilisateur, Salle, Reservation, Notification, enums
  repositories/           Accès aux données CSV (CsvRepository générique + 1 classe par entité)
  services/               Logique métier (auth, salles, réservations, règles, notifications)
  routes/                 Blueprints Flask (auth, disponibilités, réservations, admin)
  utils/                  Décorateurs (login/admin requis), helpers
  templates/ static/      Vues Jinja2 + CSS
scripts/init_data.py      Données de démonstration
tests/                    Tests pytest des règles métier
data/                     Fichiers CSV (générés, ignorés par git)
```

Flux d'une requête : `route` → `service` (règles) → `repository` → fichier CSV.
Les routes ne lisent jamais les CSV directement, et les services ne connaissent pas Flask.

## Ajouter une fonctionnalité

- **Nouvelle page** : créer `app/routes/xxx.py` avec un `Blueprint`, l'ajouter à `BLUEPRINTS` dans `app/routes/__init__.py`, créer le template.
- **Nouvelle entité** : dataclass dans `app/models/` (hérite de `CsvModel`), puis repository de 3 lignes héritant de `CsvRepository`. Le CRUD est hérité.
- **Nouvelle règle de gestion** : méthode `verifier_xxx` dans `app/services/regles.py`, appelée depuis `verifier()`, et paramètre dans `config.py`.
- **Passer à une base de données** : réécrire les repositories (même interface) et modifier `app/extensions.py`. Services et routes restent identiques.
- **Emails** : étendre `NotificationService.notifier()`.

## Prochaines étapes (hors MVP)

- Gestion des comptes par l'administrateur
- Import CSV de l'emploi du temps (blocage des créneaux de cours)
- Tableau de bord de supervision
- Tâche planifiée (cron) pour l'expiration au lieu du déclenchement à la consultation
# reservation-salles-emi
# reservation-salles-emi
