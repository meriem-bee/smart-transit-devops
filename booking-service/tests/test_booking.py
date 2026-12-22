from datetime import date, timedelta

from app import qr

INTERNAL = {"X-Internal-Token": "test-internal"}


def _payload(**over):
    data = {
        "passenger_name": "Amine Benali",
        "passenger_email": "amine@example.com",
        "origin": "Alger Centre",
        "destination": "Bab Ezzouar",
        "travel_date": str(date.today() + timedelta(days=1)),
    }
    data.update(over)
    return data


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_booking_returns_signed_qr(client):
    r = client.post("/bookings", json=_payload())
    assert r.status_code == 201
    body = r.json()
    tid = body["ticket"]["id"]
    assert body["ticket"]["status"] == "VALID"
    assert body["qr_payload"] == f"TKT:{tid}:{qr.sign(tid)}"


def test_qr_png_is_an_image(client):
    tid = client.post("/bookings", json=_payload()).json()["ticket"]["id"]
    r = client.get(f"/bookings/{tid}/qr")
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert r.content[:8] == b"\x89PNG\r\n\x1a\n"


def test_invalid_email_rejected(client):
    assert client.post("/bookings", json=_payload(passenger_email="pas-un-email")).status_code == 422


def test_past_date_rejected(client):
    past = str(date.today() - timedelta(days=1))
    assert client.post("/bookings", json=_payload(travel_date=past)).status_code == 422


def test_get_unknown_booking_404(client):
    assert client.get("/bookings/inexistant").status_code == 404


def test_consume_once_then_409(client):
    tid = client.post("/bookings", json=_payload()).json()["ticket"]["id"]
    first = client.post(f"/internal/tickets/{tid}/consume", headers=INTERNAL)
    assert first.status_code == 200
    assert first.json()["ticket"]["status"] == "USED"
    second = client.post(f"/internal/tickets/{tid}/consume", headers=INTERNAL)
    assert second.status_code == 409


def test_consume_requires_internal_token(client):
    tid = client.post("/bookings", json=_payload()).json()["ticket"]["id"]
    assert client.post(f"/internal/tickets/{tid}/consume").status_code == 401


def test_cancelled_ticket_cannot_be_used(client):
    tid = client.post("/bookings", json=_payload()).json()["ticket"]["id"]
    assert client.post(f"/bookings/{tid}/cancel").status_code == 200
    assert client.post(f"/internal/tickets/{tid}/consume", headers=INTERNAL).status_code == 410


def test_metrics_exposed(client):
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "bookings_created_total" in r.text


def test_home_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "Réserver" in r.text
