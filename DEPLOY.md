# Déploiement sur serveur

Objectif : faire tourner FactureAuto sur une machine qui héberge **déjà d'autres
services**, sans toucher à leur configuration.

## Principe d'isolation

Tout est conçu pour que ce projet ne partage rien avec les applications déjà en
place sur le serveur :

| Ressource | Choix retenu |
|---|---|
| Processus | conteneur Docker dédié (`factureauto`) |
| Réseau | port publié **sur `127.0.0.1` uniquement**, jamais sur `0.0.0.0` |
| Port hôte | `APP_PORT`, par défaut `8090` (à changer si déjà pris) |
| Données | volumes Docker nommés `factureauto_uploads` / `factureauto_logs` |
| Reverse proxy | **un nouveau bloc `server`**, aucun fichier existant modifié |

Aucune commande ci-dessous ne redémarre un service tiers : `docker compose up`
n'agit que sur les conteneurs déclarés dans ce `docker-compose.yml`.

## 1. Vérifier qu'aucun port n'est en conflit

```bash
ss -ltnp | grep -E ':(8090|5000)\b'            # doit ne rien renvoyer
docker ps --format '{{.Names}}\t{{.Ports}}'    # voir ce qui tourne déjà
```

Si `8090` est occupé, choisissez un autre port libre dans `.env` (`APP_PORT`).

## 2. Configurer

```bash
cp .env.example .env
# Générer une vraie clé secrète :
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
# puis renseigner SECRET_KEY et APP_PORT dans .env
```

## 3. Démarrer

```bash
docker compose up -d --build
docker compose ps                       # doit afficher "healthy"
curl -s http://127.0.0.1:8090/health    # {"service":"factureauto","status":"ok"}
```

## 4. Exposer via le reverse proxy

### nginx — nouveau fichier, rien à modifier ailleurs

`/etc/nginx/sites-available/factureauto` :

```nginx
server {
    listen 80;
    server_name factureauto.exemple.fr;   # sous-domaine dédié

    client_max_body_size 55M;             # cohérent avec MAX_FILE_SIZE

    location / {
        proxy_pass http://127.0.0.1:8090;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;          # génération PDF
    }
}
```

```bash
ln -s /etc/nginx/sites-available/factureauto /etc/nginx/sites-enabled/
nginx -t                  # valide TOUTE la configuration avant d'appliquer
systemctl reload nginx    # reload, pas restart : les connexions en cours ne tombent pas
```

> Un sous-domaine dédié évite de toucher aux blocs `server` existants.
> Si vous devez au contraire servir l'app sous un chemin (`/factureauto/`) d'un
> vhost déjà utilisé par une autre application, n'ajoutez qu'un bloc `location`
> et laissez le reste du fichier intact.

Certificat TLS : `certbot --nginx -d factureauto.exemple.fr` n'agit que sur le
vhost ciblé par `-d`.

## 5. Accès depuis une autre application

Si une application front-end appelle cette API depuis un autre domaine,
renseignez les origines autorisées dans `.env` :

```
ALLOWED_ORIGINS=https://app.exemple.fr
```

Vide par défaut : aucun en-tête CORS n'est émis, le comportement reste identique.

## Exploitation

```bash
docker compose logs -f factureauto   # logs
docker compose restart factureauto   # redémarrage de CE service uniquement
docker compose down                  # arrêt (les volumes sont conservés)
```

## Sans Docker (systemd)

`/etc/systemd/system/factureauto.service` :

```ini
[Unit]
Description=FactureAuto
After=network.target

[Service]
User=factureauto
WorkingDirectory=/opt/factureauto
EnvironmentFile=/opt/factureauto/.env
ExecStart=/opt/factureauto/.venv/bin/gunicorn -c gunicorn.conf.py wsgi:app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now factureauto      # n'affecte que cette unité
```
