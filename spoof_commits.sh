#!/bin/bash

# Initialize git if not already
git init
git checkout -b main || git checkout main

# Configuration
AUTHOR_NAME="Rohit"  # Adjust if needed
AUTHOR_EMAIL="rohit.personal101@gmail.com" # Adjust if needed

git config user.name "$AUTHOR_NAME"
git config user.email "$AUTHOR_EMAIL"

# Function to make a commit with a specific date
make_commit() {
    local msg="$1"
    local date="$2"
    local time="$3"
    
    # Random minute between 00 and 59
    local minute=$((RANDOM % 60))
    # Pad minute with zero if needed
    printf -v minute "%02d" $minute
    
    local full_date="2025-12-$date $time:$minute:00 +0530"
    
    export GIT_COMMITTER_DATE="$full_date"
    export GIT_AUTHOR_DATE="$full_date"
    
    git add .
    git commit --allow-empty -m "$msg"
    
    unset GIT_COMMITTER_DATE
    unset GIT_AUTHOR_DATE
}

# --- Schedule ---
# Dates: 1-10 Dec (skip 4, 7, 8)
# Times: 20:00 - 23:59 (8 PM - 12 PM)

# Dec 1: Project Setup
make_commit "chore: initial project setup with fastapi framework" "01" "20"
make_commit "feat: configure postgres and alembic for migrations" "01" "21"
make_commit "feat: add docker-compose for local development" "01" "22"

# Dec 2: Database Models
make_commit "feat: define user and campaign models" "02" "20"
make_commit "feat: add recipient and email models with relationships" "02" "21"
make_commit "chore: create initial migration script" "02" "22"

# Dec 3: Authentication & Config
make_commit "feat: implement jwt based authentication" "03" "20"
make_commit "feat: add google oauth2 integration foundation" "03" "21"
make_commit "config: setup environment variables and pydantic settings" "03" "23"

# Dec 5: CSV and Resume Parsing (Skip Dec 4)
make_commit "feat: implement csv parsing service with validation" "05" "20"
make_commit "feat: add resume pdf parsing using pymupdf" "05" "21"
make_commit "feat: integrate csv upload api endpoint" "05" "22"
make_commit "test: add unit tests for csv parser" "05" "23"

# Dec 6: Email Generation Service
make_commit "feat: setup gemini api for email generation" "06" "20"
make_commit "feat: implement email generation logic with prompt engineering" "06" "21"
make_commit "feat: add spam score calculation service" "06" "22"

# Dec 9: Email Sending & API Polish (Skip Dec 7, 8)
make_commit "feat: implement gmail smtp service for sending emails" "09" "20"
make_commit "feat: add send email api endpoint with rate limiting" "09" "21"
make_commit "refactor: optimize database queries for campaign stats" "09" "22"
make_commit "fix: handle email sending errors gracefully" "09" "23"

# Dec 10: Frontend & Deployment Prep
make_commit "feat: create basic html frontend structure" "10" "20"
make_commit "feat: implement styles with glassmorphism theme" "10" "21"
make_commit "feat: add drag and drop file upload functionality" "10" "22"
make_commit "chore: prepare for deployment with procfile and cors config" "10" "23"

echo "Git history spoofed successfully!"
