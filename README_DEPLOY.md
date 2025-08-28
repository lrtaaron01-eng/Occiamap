# Deploy — occiamap

## Option A — Docker (any VPS)
```bash
docker build -t occiamap:latest .
docker run -d --name occiamap -p 8000:8000 --env-file .env occiamap:latest
# Open http://localhost:8000
```

## Option B — Render
1. Push ce dossier sur GitHub.
2. Sur Render: *New +* > *Blueprint* et sélectionne `render.yaml`.
3. Ajoute les variables d'env ci-dessous.

## Option C — Railway
1. *New Project* > *Deploy from GitHub*, sélectionne ce repo.
2. Commande de démarrage: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.

## Option D — Fly.io
```bash
flyctl launch --no-deploy
flyctl deploy
```

## Variables d'environnement (fichier `.env`)
# OcciAMAP
# DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/occiamap
# For SQLite (default): sqlite:///./occiamap.db
PYTHONUNBUFFERED=1


---
## Notes
- L'app expose le **frontend statique** et l'API sur le **même service**.
- SQLite convient pour démo. En prod sérieuse, passe à Postgres et définis `DATABASE_URL`.
