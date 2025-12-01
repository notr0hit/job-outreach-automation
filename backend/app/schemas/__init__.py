from datetime import datetime
from pydantic import BaseModel, EmailStr
from app.models.campaign import CampaignStatus
from app.models.recipient import RecipientStatus
from app.models.email import EmailStatus


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Campaign Schemas
class CampaignCreate(BaseModel):
    name: str


class CampaignUpdate(BaseModel):
    name: str | None = None
    status: CampaignStatus | None = None


class CampaignResponse(BaseModel):
    id: int
    name: str
    status: CampaignStatus
    resume_summary: str | None
    total_recipients: int
    emails_sent: int
    emails_opened: int
    emails_replied: int
    created_at: datetime

    class Config:
        from_attributes = True


# Recipient Schemas
class RecipientBase(BaseModel):
    name: str
    email: EmailStr
    company: str | None = None
    role: str | None = None


class RecipientCreate(RecipientBase):
    pass


class RecipientResponse(RecipientBase):
    id: int
    status: RecipientStatus
    created_at: datetime

    class Config:
        from_attributes = True


# Email Schemas
class EmailPreview(BaseModel):
    recipient_id: int
    recipient_name: str
    recipient_email: str
    company: str | None
    subject: str
    body: str
    status: EmailStatus


class EmailGenerateRequest(BaseModel):
    regenerate: bool = False  # If true, regenerate existing emails


# CSV Upload Response
class CSVUploadResponse(BaseModel):
    total_rows: int
    valid_rows: int
    invalid_rows: int
    duplicates_removed: int
    errors: list[str]


# Resume Upload Response
class ResumeUploadResponse(BaseModel):
    success: bool
    summary: str
    skills: list[str]
    years_experience: int | None
    target_roles: list[str]


# Auth Schemas
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GoogleAuthURL(BaseModel):
    auth_url: str
