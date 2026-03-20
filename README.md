# RecruTech — API de mise en relation cabinets / candidats

## Présentation métier

RecruTech est une API back-end qui met en relation des cabinets de
recrutement avec des candidats. Elle permet à des cabinets de publier
des offres d'emploi et de gérer les candidatures reçues, tandis que
les candidats peuvent postuler et suivre l'état de leurs candidatures.

### Public cible
- Cabinets de recrutement (PME, ETI) souhaitant centraliser leur processus
- Recruteurs et managers gérant des offres et des candidats
- Candidats cherchant à postuler et suivre leurs candidatures

### Valeur ajoutée
- Gestion fine des rôles (manager / recruteur / candidat)
- Isolation stricte des données par cabinet
- API REST documentée et sécurisée, prête à être consommée par un front

---

## Périmètre fonctionnel (MVP)

### Ce que couvre le module
- Gestion des cabinets de recrutement
- Gestion des recruteurs et managers rattachés à un cabinet
- Gestion des profils candidats
- Publication et consultation d'offres d'emploi
- Dépôt et suivi de candidatures
- Authentification JWT avec rôles distincts
- API REST documentée (Swagger/OpenAPI)
- Déploiement sur Azure App Service

### Ce qui n'est pas géré (hors MVP)
- Messagerie interne entre recruteurs et candidats
- Notifications email
- Matching automatique candidat / offre
- Paiement ou abonnement
- Interface front-end

---

## Stack technique

| Composant        | Technologie                        |
|------------------|------------------------------------|
| Langage          | Python 3.13                        |
| Framework        | Django 5.x + Django REST Framework |
| Authentification | JWT (SimpleJWT)                    |
| Base de données  | PostgreSQL 15 (Azure)              |
| Conteneurisation | Docker + Gunicorn                  |
| Hébergement      | Azure App Service (France Central) |
| CI/CD            | GitHub Actions                     |
| Documentation    | drf-spectacular (Swagger/OpenAPI)  |
| Tests            | pytest + factory-boy               |

---

## Installation locale

### Prérequis
- Python 3.13
- Git
- Docker Desktop (optionnel)

### Mise en place
```bash
git clone https://github.com/TON_COMPTE/application_rh.git
cd application_rh

python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### Variables d'environnement

Crée un fichier `.env` à la racine :
```
SECRET_KEY=ta-cle-secrete
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### Lancer le serveur
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

L'API est accessible sur `http://127.0.0.1:8000/api/`
La documentation Swagger sur `http://127.0.0.1:8000/api/docs/`

---

## Lancer les tests
```bash
pytest
pytest --cov=. --cov-report=term-missing  # avec couverture
```

---

## URL de production

**https://recrutech-app.azurewebsites.net/api/docs/**

---

## Structure du projet
```
application_rh/
├── recrutech/          # Configuration Django
│   ├── settings.py
│   ├── settings_prod.py
│   ├── settings_test.py
│   └── urls.py
├── accounts/           # Utilisateurs, auth, rôles
├── agencies/           # Cabinets de recrutement
├── candidates/         # Profils candidats
├── jobs/               # Offres et candidatures
├── tests/              # Tests pytest
├── Dockerfile
├── entrypoint.sh
├── requirements.txt
└── .github/
    └── workflows/
        └── deploy.yml
```