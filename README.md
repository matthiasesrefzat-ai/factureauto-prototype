# FacturationAuto 📄

Générez des factures automatiquement depuis vos relevés bancaires PDF/CSV.

![Python](https://img.shields.io/badge/Python-3.11-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🚀 Fonctionnalités

- **Import flexible** : PDF, CSV et formats bancaires bruts
- **Parsing intelligent** : Formats Qonto, CSV général, brut
- **Génération PDF** : Factures professionnelles avec TVA
- **Mode groupé** : Regrouper les transactions par client
- **Export ZIP** : Téléchargement complet des factures

## 🛠️ Installation locale

```bash
git clone https://github.com/matthiasesrefzat-ai/factureauto-prototype.git
cd factureauto-prototype

cp .env.example .env          # puis renseigner SECRET_KEY

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python app.py                 # http://127.0.0.1:5000
```

## 🌐 Mise en production

Serveur WSGI (gunicorn), et non le serveur de développement Flask :

```bash
gunicorn -c gunicorn.conf.py wsgi:app
```

ou via Docker :

```bash
docker compose up -d --build
```

Procédure complète (port dédié, reverse proxy, cohabitation avec les autres
services déjà présents sur la machine) : voir **[DEPLOY.md](DEPLOY.md)**.

## 🔌 Points d'entrée

| Route | Méthode | Rôle |
|---|---|---|
| `/` | GET | Interface web |
| `/health` | GET | Sonde de santé (`{"status":"ok"}`) |
| `/analyser` | POST | Analyse des fichiers (`multipart/form-data`, champ `files`) |
| `/generer` | POST | Génération des factures (JSON) → archive ZIP |

## ⚙️ Configuration

Variables lues depuis `.env` (voir `.env.example`) :

| Variable | Défaut | Rôle |
|---|---|---|
| `SECRET_KEY` | — | Clé de session Flask (**à changer en production**) |
| `MAX_FILE_SIZE` | `52428800` | Taille max des uploads (octets) |
| `PORT` | `5000` | Port d'écoute de l'application |
| `APP_BIND` / `APP_PORT` | `127.0.0.1` / `8090` | Publication du conteneur sur l'hôte |
| `WEB_CONCURRENCY` | `2` | Workers gunicorn |
| `WEB_TIMEOUT` | `120` | Timeout requête (parsing PDF) |
| `ALLOWED_ORIGINS` | *(vide)* | Origines CORS autorisées, si appel depuis un autre domaine |
