"""Configuration des tests : SQLite en fichier temporaire -> pas besoin de PostgreSQL dans Jenkins."""
import os
import sys
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["QR_SECRET"] = "test-secret"
os.environ["INTERNAL_API_TOKEN"] = "test-internal"
os.environ["DB_CONNECT_RETRIES"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c
