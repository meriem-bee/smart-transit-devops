import hashlib
import hmac

from app.booking_client import parse_and_verify


def qr_for(ticket_id: str, secret: str = "test-secret") -> str:
    sig = hmac.new(secret.encode(), ticket_id.encode(), hashlib.sha256).hexdigest()[:32]
    return f"TKT:{ticket_id}:{sig}"


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_parse_valid_qr():
    assert parse_and_verify(qr_for("t-1")) == "t-1"


def test_parse_rejects_forged_signature():
    assert parse_and_verify(qr_for("t-1", secret="mauvais-secret")) is None


def test_parse_rejects_garbage():
    assert parse_and_verify("bonjour") is None


def test_valid_ticket_accepted(client):
    r = client.post("/validate", json={"qr_payload": qr_for("t-1"), "gate_id": "G1"})
    assert r.status_code == 200
    assert r.json()["valid"] is True
    assert r.json()["result"] == "ACCEPTED"


def test_second_scan_rejected(client):
    client.post("/validate", json={"qr_payload": qr_for("t-2")})
    r = client.post("/validate", json={"qr_payload": qr_for("t-2")})
    assert r.status_code == 409
    assert r.json()["result"] == "ALREADY_USED"


def test_forged_qr_rejected(client):
    r = client.post("/validate", json={"qr_payload": qr_for("t-1", secret="pirate")})
    assert r.status_code == 400
    assert r.json()["result"] == "INVALID_QR"


def test_unknown_ticket(client):
    r = client.post("/validate", json={"qr_payload": qr_for("inconnu")})
    assert r.status_code == 404


def test_history_and_stats(client):
    client.post("/validate", json={"qr_payload": qr_for("t-1")})
    hist = client.get("/validations", params={"ticket_id": "t-1"}).json()
    assert len(hist) >= 1
    assert client.get("/stats").json()["total"] >= 1


def test_metrics_exposed(client):
    client.post("/validate", json={"qr_payload": "nimporte"})
    assert "ticket_validations_total" in client.get("/metrics").text


def test_home_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "Scanner" in r.text


def test_qr_reader_script(client):
    r = client.get("/ui/jsQR.js")
    assert r.status_code == 200
    assert "javascript" in r.headers["content-type"]
