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

from app.booking_client import ConsumeResult, get_booking_client  # noqa: E402
from app.main import app  # noqa: E402


class FakeBookingClient:
    """Simule le booking-service : un ticket ne peut être consommé qu'une fois."""

    def __init__(self):
        self.used: set[str] = set()
        self.known = {"t-1", "t-2"}

    def consume(self, ticket_id: str) -> ConsumeResult:
        if ticket_id not in self.known:
            return ConsumeResult(404, {"detail": "ticket introuvable"})
        if ticket_id in self.used:
            return ConsumeResult(409, {"detail": "ticket déjà utilisé"})
        self.used.add(ticket_id)
        return ConsumeResult(200, {"ticket": {"id": ticket_id, "passenger_name": "Amine"}})

    def ping(self) -> bool:
        return True


@pytest.fixture()
def client():
    fake = FakeBookingClient()
    app.dependency_overrides[get_booking_client] = lambda: fake
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
