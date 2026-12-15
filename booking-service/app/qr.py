"""Module "QR Generator".

Contenu d'un QR :  TKT:<ticket_id>:<signature>
  - signature = HMAC-SHA256(QR_SECRET, ticket_id), tronquée à 32 caractères hex.
  - Sans connaître QR_SECRET, personne ne peut fabriquer un faux QR valide.
"""
import hashlib
import hmac
import io

import qrcode

from app import config

PREFIX = "TICKET"


def sign(ticket_id: str, secret: str | None = None) -> str:
    key = (secret or config.QR_SECRET).encode()
    return hmac.new(key, ticket_id.encode(), hashlib.sha256).hexdigest()[:32]


def build_payload(ticket_id: str) -> str:
    return f"{PREFIX}:{ticket_id}:{sign(ticket_id)}"


def make_png(payload: str) -> bytes:
    img = qrcode.make(payload)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
