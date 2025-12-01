import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dataclasses import dataclass

from app.config import get_settings


@dataclass
class SendResult:
    success: bool
    message_id: str | None = None
    error: str | None = None


def send_email(
    to_email: str,
    subject: str,
    body: str,
) -> SendResult:
    """Send email using Gmail SMTP with app password."""
    settings = get_settings()
    
    if not settings.gmail_email or not settings.gmail_app_password:
        return SendResult(
            success=False,
            error="Gmail credentials not configured. Set GMAIL_EMAIL and GMAIL_APP_PASSWORD in .env"
        )
    
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = settings.gmail_email
        message["To"] = to_email
        
        # Add plain text body
        part = MIMEText(body, "plain")
        message.attach(part)
        
        # Create secure SSL context
        context = ssl.create_default_context()
        
        # Send email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(settings.gmail_email, settings.gmail_app_password)
            server.sendmail(settings.gmail_email, to_email, message.as_string())
        
        return SendResult(success=True, message_id="sent")
        
    except smtplib.SMTPAuthenticationError as e:
        return SendResult(
            success=False,
            error=f"Gmail authentication failed. Check your email and app password. Error: {str(e)}"
        )
    except Exception as e:
        return SendResult(success=False, error=str(e))
