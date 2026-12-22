"""Validation Service : scanne un QR, vérifie la signature, demande au booking-service
de consommer le ticket, enregistre le résultat et expose des métriques."""
import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import config, ui
from app.booking_client import BookingClient, get_booking_client, parse_and_verify
from app.database import get_db, init_db, wait_for_db
from app.models import Validation
from app.schemas import ValidateRequest, ValidateResponse, ValidationOut

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
log = logging.getLogger(config.APP_NAME)

# Métrique demandée par le sujet : "Monitor the number of ticket validations"
VALIDATIONS = Counter("ticket_validations_total", "Nombre de validations de tickets", ["result"])

# code HTTP renvoyé par booking-service -> (résultat, message)
_STATUS_MAP = {
    404: ("NOT_FOUND", "ticket introuvable"),
    409: ("ALREADY_USED", "ticket déjà utilisé"),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_db()
    init_db()
    log.info("%s version=%s démarré, booking=%s", config.APP_NAME, config.APP_VERSION,
             config.BOOKING_SERVICE_URL)
    yield


app = FastAPI(title="Smart Transit - Validation Service", version=config.APP_VERSION,
              lifespan=lifespan)
app.include_router(ui.router)


def _record(db: Session, req: ValidateRequest, result: str, message: str,
            ticket_id: str | None) -> None:
    db.add(Validation(ticket_id=ticket_id, gate_id=req.gate_id, result=result, message=message))
    db.commit()
    VALIDATIONS.labels(result).inc()
    log.info("validation gate=%s ticket=%s result=%s", req.gate_id, ticket_id, result)


@app.get("/health", tags=["ops"])
def health():
    return {"status": "ok", "service": config.APP_NAME, "version": config.APP_VERSION}


@app.get("/ready", tags=["ops"])
def ready(client: BookingClient = Depends(get_booking_client)):
    """Vérifie que le booking-service répond (preuve de communication inter-services)."""
    ok = client.ping()
    return Response(content='{"booking_service":"%s"}' % ("up" if ok else "down"),
                    media_type="application/json", status_code=200 if ok else 503)


@app.get("/metrics", tags=["ops"])
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/validate", response_model=ValidateResponse, tags=["validation"])
def validate(req: ValidateRequest, response: Response, db: Session = Depends(get_db),
             client: BookingClient = Depends(get_booking_client)):
    # 1) Vérification locale de la signature HMAC (aucun appel réseau pour un faux QR)
    ticket_id = parse_and_verify(req.qr_payload)
    if ticket_id is None:
        _record(db, req, "INVALID_QR", "QR invalide ou falsifié", None)
        response.status_code = 400
        return ValidateResponse(valid=False, result="INVALID_QR", message="QR invalide ou falsifié")

    # 2) Appel HTTP au booking-service pour consommer le ticket de façon atomique
    try:
        res = client.consume(ticket_id)
    except httpx.HTTPError as exc:
        log.error("booking-service injoignable : %s", exc)
        response.status_code = 503
        return ValidateResponse(valid=False, result="SERVICE_UNAVAILABLE",
                                message="booking-service injoignable", ticket_id=ticket_id)

    if res.status_code == 200:
        name = res.data.get("ticket", {}).get("passenger_name")
        _record(db, req, "ACCEPTED", "ticket validé - bon voyage !", ticket_id)
        return ValidateResponse(valid=True, result="ACCEPTED", message="ticket validé - bon voyage !",
                                ticket_id=ticket_id, passenger_name=name)

    if res.status_code == 410:
        detail = res.data.get("detail", "")
        result = "EXPIRED" if "expir" in detail else "CANCELLED"
        message = detail or "ticket non utilisable"
    else:
        result, message = _STATUS_MAP.get(res.status_code, ("ERROR", "erreur booking-service"))

    _record(db, req, result, message, ticket_id)
    response.status_code = 409 if result == "ALREADY_USED" else (
        404 if result == "NOT_FOUND" else 400 if result in ("EXPIRED", "CANCELLED") else 502)
    return ValidateResponse(valid=False, result=result, message=message, ticket_id=ticket_id)


@app.get("/validations", response_model=list[ValidationOut], tags=["validation"])
def list_validations(ticket_id: str | None = None, limit: int = 50, db: Session = Depends(get_db)):
    q = select(Validation).order_by(Validation.id.desc()).limit(max(1, min(limit, 200)))
    if ticket_id:
        q = q.where(Validation.ticket_id == ticket_id)
    return db.scalars(q).all()


@app.get("/stats", tags=["validation"])
def stats(db: Session = Depends(get_db)):
    rows = db.execute(select(Validation.result, func.count()).group_by(Validation.result)).all()
    by_result = {r: c for r, c in rows}
    return {"total": sum(by_result.values()), "by_result": by_result}
