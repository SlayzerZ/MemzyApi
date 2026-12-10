# Miamzy API

API REST développée avec **FastAPI**, **SQLAlchemy**, **PostgreSQL** et **Redis**.

Le projet permet notamment de gérer les utilisateurs, les restaurants, les commandes, les paiements et les codes promotionnels.

## 1. Technologies utilisées

- Python 3.12
- FastAPI
- SQLAlchemy 2
- PostgreSQL 17
- Redis
- Pydantic
- Alembic
- Pytest
- HTTPX
- Docker Compose

## 2. Prérequis

Avant de commencer, installer :

- Python 3.12 ou supérieur
- Docker Desktop
- Docker Compose
- Git

## 3. Installation du projet

Cloner le dépôt :

```bash
git clone https://github.com/SlayzerZ/MemzyApi.git
cd miamzy
```

Créer un environnement virtuel :

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Installer les dépendances :

```powershell
pip install -r requirements.txt
```

## 4. Configuration

Créer un fichier `.env` à partir du `.env.example` à la racine du projet et configurer les variables

Les variables permettent de séparer la base de développement de la base réservée aux tests.

**Important :** ne jamais utiliser la base `miamzy` pour exécuter les tests automatisés.

## 5. Démarrage des services

Démarrer PostgreSQL et Redis avec Docker Compose :

```powershell
docker compose up -d
```

Vérifier que les conteneurs fonctionnent :

```powershell
docker compose ps
```

Les services doivent être opérationnels avant de démarrer l'API.

## 6. Initialisation de la base de données

Appliquer les migrations Alembic :

```powershell
alembic upgrade head
```

Cette commande crée ou met à jour les tables selon les migrations du projet.

Appliquer les données initiales :

```powershell
python -m scripts.seed 
```

Cette commande initialise des données de départ dans la db du projet.

## 7. Lancement de l'API

Démarrer le serveur de développement :

```powershell
uvicorn app.main:app --reload
```

L'API est accessible à l'adresse :

http://127.0.0.1:8000

### Documentation interactive

Swagger UI :

http://127.0.0.1:8000/docs

Documentation ReDoc :

http://127.0.0.1:8000/redoc

## 8. Lancement des tests automatisés

Les tests utilisent une base PostgreSQL distincte.

Pour lancer l'ensemble des tests :

```powershell
python -m pytest -v
```
Cette commande exécute automatiquement les tests présents dans le dossier `tests/`.


Pour lancer une partie des tests :

```powershell
python -m pytest <chemin_du_test> -v
```


Pour arrêter l'exécution dès le premier échec :

```powershell
python -m pytest -v -x
```

**Attention :** les tests réinitialisent les tables de la base configurée dans `TEST_DATABASE_URL`. Vérifier cette variable avant de les lancer.

## 9. Fonctionnalités couvertes par les tests

La suite de tests automatisés vérifie notamment :

- La création et la consultation des commandes.
- La prévention du double paiement.
- L'idempotence des paiements.
- Le plafonnement des listes.
- L'absence de données sensibles dans les profils utilisateurs.
- Le comportement des routes lorsqu'une ressource n'existe pas (`404`).
- L'application et la validation des codes promotionnels.
- La gestion des limites d'utilisation des promotions.

## 10. Structure du projet

```text
miamzy/
│
├── app/
│   ├── models/
│   ├── middleware/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── config.py
│   ├── database.py
│   ├── redis_client.py
│   └── main.py
│
├── migrations/
│
├── scripts/
│   └── seed.py
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_rate_limit.py
│   └── test_promo_orders.py
│
├── .env
├── .env.example
├── .gitignore
├── alembic.ini
├── contrat.yaml
├── docker-compose.yaml
├── requirements.txt
├── REPONSES.md
├── DECISIONS.md
├── PROMPTS.md
└── README.md
```

## 11. Arrêt des services

Pour arrêter les conteneurs sans supprimer les données :

```powershell
docker compose stop
```

Pour les redémarrer :

```powershell
docker compose start
```

Pour tout supprimer :

```powershell
docker compose down -v
```

---

**Miamzy API — Projet de développement d'une API REST.**