import os

# Écoute sur toutes les interfaces DU CONTENEUR uniquement.
# La publication vers l'extérieur est gérée par docker-compose / le reverse proxy.
bind = f"0.0.0.0:{os.environ.get('PORT', '5000')}"
workers = int(os.environ.get('WEB_CONCURRENCY', '2'))
threads = int(os.environ.get('WEB_THREADS', '4'))
# Le parsing PDF et la génération de factures peuvent être longs.
timeout = int(os.environ.get('WEB_TIMEOUT', '120'))
graceful_timeout = 30
keepalive = 5
accesslog = '-'
errorlog = '-'
loglevel = os.environ.get('LOG_LEVEL', 'info')
