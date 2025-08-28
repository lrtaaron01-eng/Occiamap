# OcciAMAP — AMAP locale pour l'Occitanie (MVP)

Une petite application **open-source** pour faciliter la vente directe type AMAP : producteurs locaux, points de retrait hebdomadaires et commandes. 
Ciblage : **Occitanie** (exemples fournis pour le **Gard (Alès/Anduze)**, l'**Hérault (Montpellier)** et la **Haute-Garonne (Toulouse)**).

## Fonctionnalités (MVP)
- Catalogue produits avec filtres (département, ville, recherche texte)
- Points de retrait avec jour/horaires
- Panier + commande (paiement à la remise — pas de paiement en ligne dans le MVP)
- Données d'exemple (seed) pour démarrer rapidement

## Démarrage rapide

### 1) Installer les dépendances
```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # ou .venv\Scripts\activate sous Windows
pip install -r requirements.txt
```

### 2) Lancer l'API + frontal
```bash
# Depuis le dossier backend
uvicorn main:app --reload
```
Puis ouvrez [http://localhost:8000](http://localhost:8000) dans votre navigateur.

> L'API est servie sous `/api/...` et le frontend statique est servi par FastAPI.

### 3) Remplir avec des données d'exemple
```bash
# Toujours dans backend
python -m seed
```

## Structure
```
occiamap/
├── backend/
│   ├── main.py          # FastAPI + endpoints
│   ├── database.py      # SQLite + session
│   ├── models.py        # SQLAlchemy ORM
│   ├── seed.py          # jeux de données Occitanie
│   └── requirements.txt
└── frontend/
    ├── index.html       # UI légère (vanilla JS)
    └── assets/
        ├── app.js
        └── style.css
```

## Notes
- **Sécurité** : pas d'authentification ni de paiement dans ce MVP. À ajouter avant toute mise en production publique.
- **Paiement** : AMAP => recommandation de **paiement sur place** (espèces/CB) lors de la remise. Intégration Stripe possible plus tard.
- **Déploiement** : vous pouvez héberger l'API (Fly.io, Render, OVH, etc.) et servir le frontend statique depuis la même app (déjà configuré via FastAPI).

## Licence
MIT
