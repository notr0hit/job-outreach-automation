# Smart Recruiter Mailer (SRM)

AI-powered personalized recruiter outreach platform that helps job seekers send highly personalized, realistic cold emails to recruiters at scale.

## Features

- **CSV Upload**: Import recruiter contacts with validation and deduplication
- **Resume Parsing**: Extract skills, experience, and generate profile summaries from PDF resumes
- **AI Email Generation**: Create unique, personalized emails for each recruiter using OpenAI
- **Spam Avoidance**: Built-in spam scoring and humanization techniques
- **Gmail Integration**: Send emails directly via Gmail API with OAuth2

## Tech Stack

- **Backend**: Python 3.11+ / FastAPI
- **Database**: PostgreSQL + SQLAlchemy 2.0
- **Queue**: Celery + Redis
- **LLM**: OpenAI GPT-4o
- **Email**: Gmail API

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- OpenAI API key
- Google Cloud OAuth credentials

### Setup

1. **Clone and setup environment**

```bash
cd backend
cp .env.example .env
# Edit .env with your API keys
```

2. **Start services with Docker**

```bash
docker-compose up -d db redis
```

3. **Install dependencies and run**

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

4. **Open API docs**

Visit http://localhost:8000/docs

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/google` | GET | Get Google OAuth URL |
| `/api/auth/google/callback` | GET | OAuth callback |
| `/api/campaigns` | POST | Create campaign |
| `/api/campaigns` | GET | List campaigns |
| `/api/campaigns/{id}/csv` | POST | Upload CSV |
| `/api/campaigns/{id}/resume` | POST | Upload resume |
| `/api/campaigns/{id}/generate` | POST | Generate emails |
| `/api/campaigns/{id}/send` | POST | Send emails |

## Project Structure

```
backend/
├── app/
│   ├── api/          # API routers
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic schemas
│   ├── services/     # Business logic
│   │   ├── csv_parser.py
│   │   ├── resume_parser.py
│   │   ├── email_generator.py
│   │   └── gmail_service.py
│   ├── config.py     # Settings
│   ├── database.py   # DB connection
│   └── main.py       # FastAPI app
├── alembic/          # Migrations
├── tests/
└── requirements.txt
```

## Resume Interview Points

This project demonstrates:

1. **Async Python** — FastAPI with async/await patterns
2. **Queue Systems** — Celery + Redis for background jobs
3. **LLM Integration** — Prompt engineering with OpenAI
4. **OAuth2 Flows** — Gmail API integration
5. **Document Processing** — PDF parsing with PyMuPDF
6. **System Design** — Rate limiting, spam avoidance
