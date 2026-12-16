"""Client HTTP vers le booking-service : c'est LA communication inter-services."""
import hashlib
import hmac
from dataclasses import dataclass

import httpx

from app import config


def parse_and_verify(qr_payload: str, secret: str | None = None) -> str | None:
    """Retourne le ticket_id si le QR est bien formé ET correctement signé, sinon None."""
    parts = qr_payload.strip().split(":")
    if len(parts) != 3 or parts[0] != "TKT":
        return None
    _, ticket_id, signature = parts
    key = (secret or config.QR_SECRET).encode()
    expected = hmac.new(key, ticket_id.encode(), hashlib.sha256).hexdigest()[:32]
    # compare_digest : comparaison en temps constant (évite les attaques par timing)
    return ticket_id if hmac.compare_digest(expected, signature) else None


@dataclass
class ConsumeResult:
    status_code: int
    data: dict


class BookingClient:
    def __init__(self, base_url: str = config.BOOKING_SERVICE_URL,
                 transport: httpx.BaseTransport | None = None):
        self._client = httpx.Client(base_url=base_url, timeout=config.HTTP_TIMEOUT,
                                    transport=transport)

    def consume(self, ticket_id: str) -> ConsumeResult:
        r = self._client.post(f"/internal/tickets/{ticket_id}/consume",
                              headers={"X-Internal-Token": config.INTERNAL_API_TOKEN})
        try:
            data = r.json()
        except ValueError:
            data = {}
        return ConsumeResult(r.status_code, data)

    def ping(self) -> bool:
        try:
            return self._client.get("/health").status_code == 200
        except httpx.HTTPError:
            return False


_default_client: BookingClient | None = None


def get_booking_client() -> BookingClient:
    """Dépendance FastAPI (remplacée par un faux client dans les tests)."""
    global _default_client
    if _default_client is None:
        _default_client = BookingClient()
    return _default_client
