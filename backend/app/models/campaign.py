from datetime import datetime
from enum import Enum
from sqlalchemy import String, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CampaignStatus(str, Enum):
    DRAFT = "draft"
    READY = "ready"
    SENDING = "sending"
    COMPLETED = "completed"
    PAUSED = "paused"


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    
    # Resume data
    resume_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    resume_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    resume_skills: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string
    
    # Campaign settings
    status: Mapped[CampaignStatus] = mapped_column(
        SQLEnum(CampaignStatus), default=CampaignStatus.DRAFT
    )
    
    # Stats
    total_recipients: Mapped[int] = mapped_column(default=0)
    emails_sent: Mapped[int] = mapped_column(default=0)
    emails_opened: Mapped[int] = mapped_column(default=0)
    emails_replied: Mapped[int] = mapped_column(default=0)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    recipients: Mapped[list["Recipient"]] = relationship(back_populates="campaign")


# Import here to avoid circular imports
from app.models.recipient import Recipient  # noqa: E402
