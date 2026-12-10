"""Connexion à la base de données avec SQLAlchemy 2."""
import logging
import time

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app import config

log = logging.getLogger(__name__)

_connect_args = {"check_same_thread": False} if config.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(config.DATABASE_URL, pool_pre_ping=True, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dépendance FastAPI : ouvre une session par requête puis la ferme."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def wait_for_db(retries: int = config.DB_CONNECT_RETRIES, delay: float = 2.0) -> None:
    """Attend que PostgreSQL soit prêt (au démarrage de Compose/K8s la DB peut être lente)."""
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            log.info("Base de données joignable (tentative %s)", attempt)
            return
        except Exception as exc:  # noqa: BLE001
            log.warning("DB pas prête (%s/%s) : %s", attempt, retries, exc)
            time.sleep(delay)
    raise RuntimeError("Impossible de se connecter à la base de données")


def init_db() -> None:
    from app import models  # noqa: F401  (enregistre les tables)
    Base.metadata.create_all(bind=engine)
