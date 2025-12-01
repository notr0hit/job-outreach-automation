import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Campaign, CampaignStatus, Recipient, RecipientStatus, Email, EmailStatus
from app.schemas import (
    CampaignCreate, 
    CampaignResponse, 
    CampaignUpdate,
    CSVUploadResponse,
    ResumeUploadResponse,
    EmailPreview,
    EmailGenerateRequest,
    RecipientResponse,
)
from app.services import csv_parser, resume_parser, email_generator

router = APIRouter()

# Default user ID for simple mode (no auth)
DEFAULT_USER_ID = 1


@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    data: CampaignCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new campaign."""
    campaign = Campaign(
        user_id=DEFAULT_USER_ID,
        name=data.name,
        status=CampaignStatus.DRAFT
    )
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)
    return campaign


@router.get("", response_model=list[CampaignResponse])
async def list_campaigns(
    db: AsyncSession = Depends(get_db),
):
    """List all campaigns."""
    result = await db.execute(
        select(Campaign).order_by(Campaign.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get campaign by ID."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.patch("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: int,
    data: CampaignUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update campaign."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if data.name is not None:
        campaign.name = data.name
    if data.status is not None:
        campaign.status = data.status
    
    await db.commit()
    await db.refresh(campaign)
    return campaign


@router.post("/{campaign_id}/csv", response_model=CSVUploadResponse)
async def upload_csv(
    campaign_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload CSV with recruiter contacts."""
    # Get campaign
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Validate file type
    if not file.filename.endswith((".csv", ".CSV")):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    # Parse CSV
    content = await file.read()
    parse_result = csv_parser.parse(content)
    
    if not parse_result.valid_recipients and parse_result.errors:
        raise HTTPException(status_code=400, detail=parse_result.errors[0])
    
    # Add recipients to database
    for recipient_data in parse_result.valid_recipients:
        recipient = Recipient(
            campaign_id=campaign_id,
            name=recipient_data["name"],
            email=recipient_data["email"],
            company=recipient_data["company"],
            role=recipient_data["role"],
            status=RecipientStatus.PENDING
        )
        db.add(recipient)
    
    # Update campaign stats
    campaign.total_recipients = len(parse_result.valid_recipients)
    
    await db.commit()
    
    return CSVUploadResponse(
        total_rows=len(parse_result.valid_recipients) + len(parse_result.invalid_rows) + parse_result.duplicates_removed,
        valid_rows=len(parse_result.valid_recipients),
        invalid_rows=len(parse_result.invalid_rows),
        duplicates_removed=parse_result.duplicates_removed,
        errors=parse_result.errors
    )


@router.post("/{campaign_id}/resume", response_model=ResumeUploadResponse)
async def upload_resume(
    campaign_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload resume PDF for personalization."""
    # Get campaign
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Validate file type
    if not file.filename.endswith((".pdf", ".PDF")):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Parse resume
    content = await file.read()
    try:
        resume_data = resume_parser.parse(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse resume: {str(e)}")
    
    # Store resume data in campaign
    campaign.resume_text = resume_data.raw_text
    campaign.resume_summary = resume_data.summary
    campaign.resume_skills = json.dumps(resume_data.skills)
    
    await db.commit()
    
    return ResumeUploadResponse(
        success=True,
        summary=resume_data.summary,
        skills=resume_data.skills,
        years_experience=resume_data.years_experience,
        target_roles=resume_data.target_roles
    )


@router.get("/{campaign_id}/recipients", response_model=list[RecipientResponse])
async def list_recipients(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
):
    """List all recipients for a campaign."""
    # Check campaign exists
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    result = await db.execute(
        select(Recipient).where(Recipient.campaign_id == campaign_id)
    )
    return result.scalars().all()


@router.post("/{campaign_id}/generate", response_model=list[EmailPreview])
async def generate_emails(
    campaign_id: int,
    request: EmailGenerateRequest = EmailGenerateRequest(),
    db: AsyncSession = Depends(get_db),
):
    """Generate personalized emails for all recipients."""
    # Get campaign
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if not campaign.resume_summary:
        raise HTTPException(status_code=400, detail="Please upload a resume first")
    
    # Get recipients
    result = await db.execute(
        select(Recipient).where(Recipient.campaign_id == campaign_id)
    )
    recipients = result.scalars().all()
    
    if not recipients:
        raise HTTPException(status_code=400, detail="No recipients found. Please upload a CSV first")
    
    # Parse resume data
    skills = json.loads(campaign.resume_skills) if campaign.resume_skills else []
    
    # Generate emails for each recipient
    previews = []
    for recipient in recipients:
        # Skip if already generated (unless regenerate=True)
        if not request.regenerate:
            result = await db.execute(
                select(Email).where(Email.recipient_id == recipient.id)
            )
            existing = result.scalar_one_or_none()
            if existing:
                previews.append(EmailPreview(
                    recipient_id=recipient.id,
                    recipient_name=recipient.name,
                    recipient_email=recipient.email,
                    company=recipient.company,
                    subject=existing.subject,
                    body=existing.body,
                    status=existing.status
                ))
                continue
        
        # Generate email
        generated = await email_generator.generate_email(
            recipient_name=recipient.name,
            recipient_email=recipient.email,
            company=recipient.company,
            role=recipient.role,
            resume_summary=campaign.resume_summary,
            resume_skills=skills,
            target_roles=["Software Engineer"],
            sender_name="Rohit"  # Default sender name
        )
        
        # Regenerate if too spammy
        generated = await email_generator.regenerate_if_spammy(
            email=generated,
            recipient_name=recipient.name,
            recipient_email=recipient.email,
            company=recipient.company,
            role=recipient.role,
            resume_summary=campaign.resume_summary,
            resume_skills=skills,
            target_roles=["Software Engineer"],
            sender_name="Rohit"
        )
        
        # Save to database
        email_record = Email(
            recipient_id=recipient.id,
            subject=generated.subject,
            body=generated.body,
            status=EmailStatus.DRAFT
        )
        db.add(email_record)
        
        # Update recipient status
        recipient.status = RecipientStatus.EMAIL_GENERATED
        
        previews.append(EmailPreview(
            recipient_id=recipient.id,
            recipient_name=recipient.name,
            recipient_email=recipient.email,
            company=recipient.company,
            subject=generated.subject,
            body=generated.body,
            status=EmailStatus.DRAFT
        ))
    
    # Update campaign status
    campaign.status = CampaignStatus.READY
    await db.commit()
    
    return previews


@router.post("/{campaign_id}/send")
async def send_emails(
    campaign_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Send all generated emails for a campaign via Gmail SMTP."""
    from app.services import gmail_service
    
    # Get campaign
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if campaign.status != CampaignStatus.READY:
        raise HTTPException(status_code=400, detail="Campaign is not ready to send. Generate emails first.")
    
    # Get all draft emails
    result = await db.execute(
        select(Email, Recipient)
        .join(Recipient)
        .where(
            Recipient.campaign_id == campaign_id,
            Email.status == EmailStatus.DRAFT
        )
    )
    email_pairs = result.all()
    
    if not email_pairs:
        raise HTTPException(status_code=400, detail="No emails to send")
    
    sent_count = 0
    failed_count = 0
    errors = []
    
    for email_record, recipient in email_pairs:
        # Send email via SMTP
        send_result = gmail_service.send_email(
            to_email=recipient.email,
            subject=email_record.subject,
            body=email_record.body
        )
        
        if send_result.success:
            email_record.status = EmailStatus.SENT
            recipient.status = RecipientStatus.SENT
            sent_count += 1
        else:
            email_record.status = EmailStatus.FAILED
            email_record.error_message = send_result.error
            failed_count += 1
            errors.append(f"{recipient.email}: {send_result.error}")
    
    # Update campaign stats
    campaign.emails_sent = sent_count
    if sent_count > 0:
        campaign.status = CampaignStatus.COMPLETED
    
    await db.commit()
    
    return {
        "sent": sent_count,
        "failed": failed_count,
        "total": len(email_pairs),
        "errors": errors[:5] if errors else []  # Return first 5 errors
    }
