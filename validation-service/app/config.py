"""Configuration du validation-service (100 % variables d'environnement)."""
import os


def _build_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "transit")
    user = os.getenv("POSTGRES_USER", "transit")
    password = os.getenv("POSTGRES_PASSWORD", "")
    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{db}"


APP_NAME = "validation-service"
APP_VERSION = os.getenv("APP_VERSION", "dev")
DATABASE_URL = _build_database_url()
# Adresse du booking-service : nom du service Docker Compose / Service Kubernetes
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://booking-service:8000")
QR_SECRET = os.getenv("QR_SECRET", "change-me-in-env")            # MÊME valeur que booking
INTERNAL_API_TOKEN = os.getenv("INTERNAL_API_TOKEN", "change-me-internal")  # MÊME valeur
HTTP_TIMEOUT = float(os.getenv("HTTP_TIMEOUT", "5"))
DB_CONNECT_RETRIES = int(os.getenv("DB_CONNECT_RETRIES", "30"))
