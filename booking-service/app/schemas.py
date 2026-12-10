"""Schémas Pydantic : ce que l'API reçoit et renvoie (visible dans Swagger /docs)."""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BookingCreate(BaseModel):
    passenger_name: str = Field(min_length=2, max_length=100, examples=["Amine Benali"])
    passenger_email: str = Field(min_length=5, max_length=120, examples=["amine@example.com"])
    origin: str = Field(min_length=2, max_length=80, examples=["Alger Centre"])
    destination: str = Field(min_length=2, max_length=80, examples=["Bab Ezzouar"])
    travel_date: date = Field(examples=["2026-12-20"])

    @field_validator("passenger_email")
    @classmethod
    def email_has_at(cls, v: str) -> str:
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("email invalide")
        return v.lower()

    @field_validator("travel_date")
    @classmethod
    def not_in_past(cls, v: date) -> date:
        if v < date.today():
            raise ValueError("la date de voyage est dans le passé")
        return v


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    passenger_name: str
    passenger_email: str
    origin: str
    destination: str
    travel_date: date
    price: float
    status: str
    created_at: datetime
    used_at: datetime | None = None


class BookingResponse(BaseModel):
    ticket: TicketOut
    qr_payload: str
    qr_image_url: str


class ConsumeResponse(BaseModel):
    ticket: TicketOut
    message: str
