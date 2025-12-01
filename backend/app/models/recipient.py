from datetime import datetime
from enum import Enum
from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RecipientStatus(str, Enum):
    PENDING = "pending"
    EMAIL_GENERATED = "email_generated"
    SENT = "sent"
    BOUNCED = "bounced"
    OPENED = "opened"
    REPLIED = "replied"


class Recipient(Base):
    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id"), index=True)
    
    # Recruiter info from CSV
    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), index=True)
    company: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    # Status
    status: Mapped[RecipientStatus] = mapped_column(
        SQLEnum(RecipientStatus), default=RecipientStatus.PENDING
    )
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="recipients")
    email_record: Mapped["Email | None"] = relationship(back_populates="recipient")


# Import here to avoid circular imports
from app.models.campaign import Campaign  # noqa: E402
from app.models.email import Email  # noqa: E402
