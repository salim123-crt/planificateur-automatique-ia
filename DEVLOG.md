# 📓 DEVLOG — ShiftSync

> Une ligne par session. Dans 3 mois tu comprendras pourquoi tu as fait tel choix.

---

## Format
```
### [DATE] — S[N] — [OBJECTIF]
- ✅ Ce qui a été fait
- ⚠️  Ce qui a bloqué
- 🔜 Prochain objectif
```

---

## Sessions

### [2026-05-14] — S1/S2 — MVP backend 30%
- ✅ Structure backend FastAPI organisée (`api`, `schemas`, `services`, `models`, `db`)
- ✅ Modèles SQLAlchemy : restaurant, employee, availability, schedule, shift
- ✅ API MVP en mémoire : restaurants, équipiers, génération de planning
- ✅ Moteur planning avec Google OR-Tools CP-SAT + fallback local
- ✅ Test API automatisé : création restaurant/équipiers/génération planning
- 🔜 Prochain objectif : brancher PostgreSQL/Alembic et remplacer le store mémoire

### [2025-XX-XX] — S1 — Infrastructure Docker + FastAPI Skeleton
- ✅ docker-compose.yml avec API, DB, Redis, Worker, Adminer
- ✅ Structure FastAPI propre avec router v1
- ✅ Health check endpoint `/health` fonctionnel
- ✅ Configuration centralisée avec pydantic-settings
- ✅ .gitignore + README.md complet
- 🔜 S2 : Schéma DB + SQLAlchemy models + Alembic migrations
