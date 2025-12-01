from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "Smart Recruiter Mailer"
    debug: bool = False
    

    # CORS
    allowed_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
        # Add your production frontend URL here later, e.g.:
        # "https://your-frontend-app.vercel.app",
    ]
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/srm"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Gemini
    gemini_api_key: str = "AIzaSyCwhJtZSSmoPfSFWHaC3_oxNzA8vSPLg9M"
    gemini_model: str = "gemini-2.0-flash"
    
    # Gmail OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/auth/google/callback"
    
    # JWT
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7  # 7 days
    
    # Gmail SMTP
    gmail_email: str = ""
    gmail_app_password: str = ""
    
    # Email Rate Limiting
    emails_per_hour: int = 20
    
    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
