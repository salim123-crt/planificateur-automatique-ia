# 🍔 ShiftSync — AI-Powered Scheduling for Fast Food

> **SaaS de planification automatique pour la restauration rapide**  
> Générez le planning optimal d'une semaine entière en **un seul clic**.

![Status](https://img.shields.io/badge/status-en%20développement-orange)
![Stack](https://img.shields.io/badge/stack-FastAPI%20%7C%20Flutter%20%7C%20OR--Tools-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🎯 Le Problème

Un manager de restauration rapide passe **3 à 5 heures par semaine** à construire son planning manuellement : équilibrer les contrats, respecter le Code du Travail, gérer les indisponibilités, couvrir les pics d'activité.

**ShiftSync réduit ça à 1 clic.**

---

## ✨ Fonctionnalités Clés

| Feature | Description | Statut |
|---|---|---|
| 🤖 **One-Click Planning** | Génération automatique du planning hebdomadaire optimal | 🔄 S6 |
| ⚖️ **Contraintes légales** | Respect automatique du Code du Travail (amplitude, repos 11h, mineurs) | 🔄 S5 |
| 📱 **App Équipier** | Voir son planning, déclarer ses dispos depuis mobile | 🔄 S11 |
| 💳 **SaaS 3€/mois/équipier** | Abonnement Stripe avec 7 jours d'essai gratuit | 🔄 S12 |
| 🏢 **Multi-restaurant** | Isolation complète des données par restaurant | 🔄 S13 |

---

## 🏗️ Architecture

```
shiftsync/
├── backend/                  # FastAPI — API REST
│   ├── app/
│   │   ├── api/v1/          # Endpoints REST
│   │   ├── core/            # Config, Auth, Settings
│   │   ├── db/              # SQLAlchemy, Sessions
│   │   ├── models/          # Tables PostgreSQL
│   │   ├── schemas/         # Pydantic — Validation
│   │   └── services/        # Logique métier + OR-Tools
│   └── tests/
├── worker/                   # Celery — Calcul asynchrone IA
├── frontend/                 # Flutter Web + Mobile (S8)
├── docker-compose.yml
└── docs/                     # Architecture Decision Records
```

---

## ⚙️ Stack Technique

### Backend
- **FastAPI** — API REST asynchrone haute performance
- **PostgreSQL 15** — Base de données relationnelle
- **SQLAlchemy 2.0** — ORM async
- **Alembic** — Migrations de base de données

### IA & Optimisation
- **Google OR-Tools (CP-SAT)** — Solveur de contraintes pour la génération de planning
- **Celery + Redis** — Calcul asynchrone (le solver peut prendre 5-30 secondes)

### Frontend
- **Flutter** — Application Web (Manager) + Mobile (Équipier)

### Business
- **Stripe** — Abonnement SaaS 3€/mois/équipier + trial 7 jours

### DevOps
- **Docker + Docker Compose** — Environnement reproductible
- **GitHub Actions** — CI/CD (à venir)

---

## 🚀 Lancer le Projet en Local

### Prérequis
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Git

### Installation

```bash
# 1. Cloner le repo
git clone https://github.com/salim123-crt/planificateur-automatique-ia.git
cd planificateur-automatique-ia

# 2. Lancer tous les services
docker-compose up --build

# 3. Vérifier que tout tourne
curl http://localhost:8000/health
```

### Services disponibles

| Service | URL | Description |
|---|---|---|
| **API** | http://localhost:8000 | FastAPI backend |
| **Docs API** | http://localhost:8000/docs | Swagger UI interactif |
| **Adminer** | http://localhost:8080 | Interface base de données |
| **PostgreSQL** | localhost:5432 | Base de données |
| **Redis** | localhost:6379 | Queue + Cache |

---

## MVP Backend Actuel

Cette version contient une première tranche exploitable du produit :

- création de restaurants
- création et listing des équipiers par restaurant
- génération d'un planning hebdomadaire
- solveur Google OR-Tools CP-SAT quand la dépendance est disponible
- fallback déterministe pour garder l'API testable en local

### Lancer l'API sans Docker

```bash
set PYTHONPATH=backend
set DEBUG=true
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Tester le backend

```bash
set PYTHONPATH=backend
set DEBUG=true
python -m pytest backend/tests -v
```

### Endpoints MVP

| Méthode | URL | Description |
|---|---|---|
| `GET` | `/api/v1/status` | État de l'API |
| `POST` | `/api/v1/restaurants` | Créer un restaurant |
| `GET` | `/api/v1/restaurants` | Lister les restaurants |
| `POST` | `/api/v1/restaurants/{id}/employees` | Ajouter un équipier |
| `GET` | `/api/v1/restaurants/{id}/employees` | Lister les équipiers |
| `POST` | `/api/v1/restaurants/{id}/schedules/generate` | Générer un planning |
| `GET` | `/api/v1/restaurants/{id}/schedules` | Lister les plannings générés |

---

## 🗺️ Roadmap

```
Phase 1 — Fondations         [S1-S3]  ████░░░░░░░░░░  En cours
Phase 2 — Core Métier        [S4-S7]  ░░░░░░░░░░░░░░  À venir
Phase 3 — Frontend Flutter   [S8-S11] ░░░░░░░░░░░░░░  À venir
Phase 4 — Business Layer     [S12-S13]░░░░░░░░░░░░░░  À venir
Phase 5 — MVP Deploy         [S14]    ░░░░░░░░░░░░░░  À venir
```

### Détail des semaines

- **S1** ✅ Infrastructure Docker + FastAPI skeleton
- **S2** 🔄 Schéma DB complet + SQLAlchemy models + Alembic
- **S3** 🔜 Auth JWT (Manager + Équipier) + RBAC
- **S4** 🔜 CRUD Employees, Contrats, Disponibilités
- **S5** 🔜 CRUD Shifts + Règles métier légales
- **S6** 🔜 **Moteur OR-Tools v1** — contraintes dures
- **S7** 🔜 Celery async + WebSocket feedback temps réel
- **S8** 🔜 Flutter Web — Dashboard Manager
- **S9** 🔜 Flutter Web — Vue Planning hebdomadaire
- **S10** 🔜 **Bouton One-Click** — Feature principale
- **S11** 🔜 Flutter Mobile — App Équipier
- **S12** 🔜 Stripe — Abonnement + Trial 7 jours
- **S13** 🔜 Multi-tenant + Onboarding restaurant
- **S14** 🔜 Deploy VPS + CI/CD + Monitoring

---

## 🧠 Le Moteur d'Optimisation

Le cœur de ShiftSync utilise **Google OR-Tools avec le solveur CP-SAT** (Constraint Programming - SAT).

### Contraintes modélisées

**Contraintes dures (légales — OBLIGATOIRES)**
- Amplitude maximale : 10h/jour
- Repos minimum entre deux shifts : 11h consécutives
- Pause obligatoire après 6h de travail
- Règles spécifiques pour les employés mineurs (-18 ans)
- Respect des contrats (heures contractuelles min/max)

**Contraintes souples (optimisation — PRÉFÉRÉES)**
- Respect des disponibilités déclarées par les équipiers
- Distribution équitable des shifts weekend
- Couverture des pics d'activité (heures de repas)
- Minimisation des heures supplémentaires

### Exemple de modélisation

```python
# Chaque shift est une variable booléenne
# shift[e][d][h] = 1 si l'employé e travaille le jour d à l'heure h
shift = {}
for e in employees:
    for d in range(7):  # 7 jours
        for h in range(24):
            shift[(e, d, h)] = model.NewBoolVar(f'shift_e{e}_d{d}_h{h}')

# Contrainte : amplitude max 10h
for e in employees:
    for d in range(7):
        model.Add(sum(shift[(e, d, h)] for h in range(24)) <= 10)
```

---

## 📊 Modèle Business

```
Tarification : 3€ HT / mois / équipier actif
Trial        : 7 jours gratuits — aucune CB requise
Facturation  : Mensuelle via Stripe
Cible        : Restaurants 10-50 équipiers → 30€ à 150€/mois
```

---

## 🤝 Contribution

Ce projet est en développement actif dans le cadre d'un projet étudiant IA & Data.

---

## 📄 License

MIT — Voir [LICENSE](LICENSE)

---

*Développé avec ❤️ et beaucoup de café ☕*
