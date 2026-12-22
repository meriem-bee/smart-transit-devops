"""Booking Service : création des réservations, génération des QR, consommation atomique."""
import logging
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone

from fastapi import Depends, FastAPI, Header, HTTPException, Response, status
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import config, qr, ui
from app.database import get_db, init_db, wait_for_db
from app.models import Ticket
from app.schemas import BookingCreate, BookingResponse, ConsumeResponse, TicketOut

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
log = logging.getLogger(config.APP_NAME)

BOOKINGS_CREATED = Counter("bookings_created_total", "Nombre de réservations créées")
TICKETS_CONSUMED = Counter("tickets_consumed_total", "Tentatives de consommation", ["result"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_db()
    init_db()
    log.info("%s version=%s démarré", config.APP_NAME, config.APP_VERSION)
    yield


app = FastAPI(title="Smart Transit - Booking Service", version=config.APP_VERSION, lifespan=lifespan)
app.include_router(ui.router)


def _check_internal_token(x_internal_token: str | None = Header(default=None)) -> None:
    if x_internal_token != config.INTERNAL_API_TOKEN:
        raise HTTPException(status_code=401, detail="token interne invalide")


# ---------------------------------------------------------------- endpoints publics
@app.get("/health", tags=["ops"])
def health():
    return {"status": "ok", "service": config.APP_NAME, "version": config.APP_VERSION}


@app.get("/metrics", tags=["ops"])
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/bookings", response_model=BookingResponse, status_code=201, tags=["bookings"])
def create_booking(body: BookingCreate, db: Session = Depends(get_db)):
    ticket = Ticket(**body.model_dump(), price=config.TICKET_PRICE, status="VALID")
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    BOOKINGS_CREATED.inc()
    log.info("booking créé ticket_id=%s %s->%s", ticket.id, ticket.origin, ticket.destination)
    return BookingResponse(
        ticket=TicketOut.model_validate(ticket),
        qr_payload=qr.build_payload(ticket.id),
        qr_image_url=f"/bookings/{ticket.id}/qr",
    )


@app.get("/bookings", response_model=list[TicketOut], tags=["bookings"])
def list_bookings(limit: int = 50, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    rows = db.scalars(select(Ticket).order_by(Ticket.created_at.desc()).limit(limit)).all()
    return rows


@app.get("/bookings/{ticket_id}", response_model=TicketOut, tags=["bookings"])
def get_booking(ticket_id: str, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket introuvable")
    return ticket


@app.get("/bookings/{ticket_id}/qr", tags=["bookings"],
         responses={200: {"content": {"image/png": {}}}})
def get_qr(ticket_id: str, db: Session = Depends(get_db)):
    if not db.get(Ticket, ticket_id):
        raise HTTPException(status_code=404, detail="ticket introuvable")
    return Response(content=qr.make_png(qr.build_payload(ticket_id)), media_type="image/png")


@app.post("/bookings/{ticket_id}/cancel", response_model=TicketOut, tags=["bookings"])
def cancel_booking(ticket_id: str, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket introuvable")
    if ticket.status != "VALID":
        raise HTTPException(status_code=409, detail=f"impossible d'annuler un ticket {ticket.status}")
    ticket.status = "CANCELLED"
    db.commit()
    db.refresh(ticket)
    return ticket


# ------------------------------------------------- endpoint interne (validation-service)
@app.post("/internal/tickets/{ticket_id}/consume", response_model=ConsumeResponse,
          tags=["internal"], dependencies=[Depends(_check_internal_token)])
def consume_ticket(ticket_id: str, db: Session = Depends(get_db)):
    """Marque le ticket comme USED de façon ATOMIQUE.

    UPDATE ... WHERE id=? AND status='VALID' : si deux portiques scannent le même QR
    en même temps, la base garantit qu'une seule requête modifie la ligne (rowcount=1),
    l'autre obtient rowcount=0 -> 409. C'est ce qui empêche la double utilisation.
    """
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        TICKETS_CONSUMED.labels("not_found").inc()
        raise HTTPException(status_code=404, detail="ticket introuvable")
    if ticket.travel_date < date.today():
        TICKETS_CONSUMED.labels("expired").inc()
        raise HTTPException(status_code=410, detail="ticket expiré")

    result = db.execute(
        update(Ticket)
        .where(Ticket.id == ticket_id, Ticket.status == "VALID")
        .values(status="USED", used_at=datetime.now(timezone.utc))
    )
    db.commit()

    if result.rowcount == 1:
        db.refresh(ticket)
        TICKETS_CONSUMED.labels("ok").inc()
        log.info("ticket consommé ticket_id=%s", ticket_id)
        return ConsumeResponse(ticket=TicketOut.model_validate(ticket), message="ticket validé")

    db.refresh(ticket)
    if ticket.status == "USED":
        TICKETS_CONSUMED.labels("already_used").inc()
        raise HTTPException(status_code=409, detail="ticket déjà utilisé")
    TICKETS_CONSUMED.labels("cancelled").inc()
    raise HTTPException(status_code=410, detail="ticket annulé")
