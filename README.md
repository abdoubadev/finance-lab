# Finance Lab — Sécurisation d'une API financière

## Présentation

Finance Lab est un projet pédagogique de cybersécurité visant à auditer et renforcer la sécurité d'une API REST de gestion financière.

L'application permet de gérer des utilisateurs, des clients, des comptes bancaires fictifs et des transactions.

**Statut : projet en cours de sécurisation.**

L'API initiale comporte volontairement plusieurs vulnérabilités étudiées dans un laboratoire isolé. Elle n'est pas destinée à un environnement de production.

## Objectifs du projet

- Auditer les vulnérabilités de l'API existante.
- Prévenir les injections SQL.
- Sécuriser le stockage des mots de passe.
- Implémenter une authentification JWT.
- Appliquer un contrôle d'accès par rôles : lecteur, gestionnaire et administrateur.
- Protéger les données sensibles, notamment les IBAN.
- Valider les données saisies.
- Sécuriser les opérations de virement.
- Renforcer les permissions MariaDB et la gestion des erreurs.
- Vérifier les corrections avec des tests fonctionnels et de sécurité.

## Technologies utilisées

| Domaine | Technologies |
| --- | --- |
| Langage | Python |
| API REST | FastAPI |
| Base de données | MariaDB |
| Connexion SQL | PyMySQL |
| Authentification cible | JWT |
| Tests | Swagger UI, Postman |
| Versionnement | Git, GitHub |
| Environnement | Kali Linux |

## Avancement de la sécurisation

| Correction | État |
| --- | --- |
| Externalisation des identifiants de connexion | Réalisée |
| Désactivation du mode debug | Réalisée |
| Paramétrage des requêtes SQL | Implémenté, tests à compléter |
| Hachage sécurisé des mots de passe | À réaliser |
| Authentification JWT | À réaliser |
| Autorisations selon les rôles | À réaliser |
| Validation des entrées | À réaliser |
| Masquage des IBAN | À réaliser |
| Sécurisation des virements | À réaliser |
| Gestion sécurisée des erreurs et du CORS | À réaliser |
| Permissions SQL à privilèges minimaux | À réaliser |

## Structure du projet

Le dépôt est complété progressivement.

```text
finance-lab/
├── .gitignore
├── config.py
├── depot.py
├── requirements.txt
└── README.md
```

D'autres fichiers, notamment `main.py`, `db.py` et les scripts SQL, seront intégrés après vérification.

## Installation locale

Créer et activer un environnement virtuel :

```bash
python -m venv .venv
source .venv/bin/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Configurer localement les variables d'environnement nécessaires à la connexion MariaDB :

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`

Le fichier `.env` ne doit jamais être publié sur GitHub.

Lorsque les fichiers applicatifs et la base de données fictive seront disponibles, démarrer l'API :

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Documentation Swagger :

`http://127.0.0.1:8000/docs`

## Tests et livrables

Les livrables prévus comprennent :

- Le code source sécurisé.
- Un script SQL de gestion des permissions.
- Une collection Postman de tests autorisés et refusés.
- Un rapport d'audit des vulnérabilités.
- Un journal des erreurs et corrections.
- Une description de pull request en anglais.

## Avertissement de sécurité

Ce projet est réservé à un usage pédagogique dans un laboratoire isolé, avec des données exclusivement fictives.

L'application n'est pas encore entièrement sécurisée. Elle ne doit pas être exposée publiquement ni utilisée avec des données bancaires réelles.

## Auteur

**abdoubadev**

Projet réalisé dans le cadre d'une formation en développement et cybersécurité.
