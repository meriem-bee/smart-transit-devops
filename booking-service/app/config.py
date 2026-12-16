"""Configuration du booking-service : TOUT vient des variables d'environnement.

Aucun mot de passe n'est écrit en dur ici. En local (Docker Compose) les valeurs
viennent du fichier .env ; dans Kubernetes elles viennent d'un ConfigMap et d'un Secret.
"""
import os


def _build_database_url() -> str:
    # 1) Si DATABASE_URL est fourni (tests, CI), on l'utilise tel quel.
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    # 2) Sinon on construit l'URL PostgreSQL à partir des morceaux
    #    (pratique pour séparer ConfigMap = host/port/db et Secret = user/password).
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "transit")
    user = os.getenv("POSTGRES_USER", "transit")
    password = os.getenv("POSTGRES_PASSWORD", "")
    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{db}"


APP_NAME = "booking-service"
APP_VERSION = os.getenv("APP_VERSION", "dev")          # injecté par Jenkins / K8s
DATABASE_URL = _build_database_url()
QR_SECRET = os.getenv("QR_SECRET", "change-me-in-env")  # clé HMAC de signature des QR
INTERNAL_API_TOKEN = os.getenv("INTERNAL_API_TOKEN", "change-me-internal")
TICKET_PRICE = float(os.getenv("TICKET_PRICE", "50.0"))  # prix simulé (DA)
DB_CONNECT_RETRIES = int(os.getenv("DB_CONNECT_RETRIES", "30"))
