from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ValidateRequest(BaseModel):
    qr_payload: str = Field(min_length=3, max_length=200, examples=["TKT:<uuid>:<signature>"])
    gate_id: str = Field(default="GATE-01", max_length=50)


class ValidateResponse(BaseModel):
    valid: bool
    result: str
    message: str
    ticket_id: str | None = None
    passenger_name: str | None = None


class ValidationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: str | None
    gate_id: str
    result: str
    message: str
    validated_at: datetime
