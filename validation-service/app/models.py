"""Table 'validations' : historique de chaque scan (accepté ou refusé)."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Validation(Base):
    __tablename__ = "validations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticket_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    gate_id: Mapped[str] = mapped_column(String(50))
    result: Mapped[str] = mapped_column(String(30), index=True)
    # ACCEPTED | ALREADY_USED | INVALID_QR | NOT_FOUND | CANCELLED | EXPIRED
    message: Mapped[str] = mapped_column(String(200))
    validated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
