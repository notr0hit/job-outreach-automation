import random
from dataclasses import dataclass
import google.generativeai as genai

from app.config import get_settings


@dataclass 
class GeneratedEmail:
    subject: str
    body: str
    spam_score: float  # 0-1, lower is better


class EmailGeneratorService:
    """AI-powered email generation with personalization and spam avoidance."""

    def __init__(self):
        # Load settings fresh each time
        settings = get_settings()
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)

    # Spam trigger phrases to avoid
    SPAM_TRIGGERS = [
        "dear sir/madam",
        "i hope this finds you well", 
        "i hope this email finds you",
        "to whom it may concern",
        "act now",
        "limited time",
        "click here",
        "unsubscribe",
        "100% free",
        "guaranteed",
    ]

    # Greeting variations for humanization
    GREETINGS = [
        "Hi {name}",
        "Hey {name}",
        "Hello {name}",
        "{name}",
    ]

    # Closing variations
    CLOSINGS = [
        "Best,",
        "Thanks,",
        "Cheers,",
        "Best regards,",
        "Thank you,",
    ]

    async def generate_email(
        self,
        recipient_name: str,
        recipient_email: str,
        company: str | None,
        role: str | None,
        resume_summary: str,
        resume_skills: list[str],
        target_roles: list[str],
        sender_name: str,
    ) -> GeneratedEmail:
        """Generate a personalized outreach email."""
        
        # Build context for LLM
        company_context = f"at {company}" if company else ""
        role_context = f"({role})" if role else ""
        skills_str = ", ".join(resume_skills[:5])
        target_role = target_roles[0] if target_roles else "Software Engineer"

        prompt = f"""Write a brief, natural recruiter outreach email from a job seeker.

Context:
- Sender: {sender_name}
- Recipient: {recipient_name} {role_context} {company_context}
- Sender's background: {resume_summary}
- Key skills: {skills_str}
- Target role: {target_role}

Requirements:
1. Keep it under 100 words
2. Sound natural and human, not like a template
3. Reference the company or role specifically if known
4. Show genuine interest without being desperate
5. Include a soft call-to-action (open to chat, would love to connect)
6. NO sales language, NO "I hope this finds you well"
7. NO bullet points or lists
8. Vary sentence structure

You are an expert at writing concise, personalized cold outreach emails that get responses. You write like a real person, not a marketer.

Return ONLY the email body, no subject line, no greeting, no signature."""

        response = await self.model.generate_content_async(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.9,
                max_output_tokens=200
            )
        )

        body_core = response.text.strip()
        
        # Add randomized greeting and closing
        greeting = random.choice(self.GREETINGS).format(name=recipient_name.split()[0])
        closing = random.choice(self.CLOSINGS)
        
        full_body = f"{greeting},\n\n{body_core}\n\n{closing}\n{sender_name}"
        
        # Generate subject line
        subject = await self._generate_subject(recipient_name, company, target_role)
        
        # Calculate spam score
        spam_score = self._calculate_spam_score(full_body, subject)

        return GeneratedEmail(
            subject=subject,
            body=full_body,
            spam_score=spam_score
        )

    async def _generate_subject(
        self, 
        recipient_name: str, 
        company: str | None,
        target_role: str
    ) -> str:
        """Generate a compelling subject line."""
        
        prompt = f"""Write a subject line for a cold outreach email to a recruiter.

Context:
- Recipient: {recipient_name}
- Company: {company or 'Unknown'}
- Seeking: {target_role} role

Requirements:
1. Keep it under 8 words
2. No spam words (Act now, Limited time, etc)
3. No all caps
4. No exclamation marks
5. Sound personal and professional
6. Mention the company if known

Return ONLY the subject line, nothing else."""

        response = await self.model.generate_content_async(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.8,
                max_output_tokens=30
            )
        )

        return response.text.strip().strip('"')

    def _calculate_spam_score(self, body: str, subject: str) -> float:
        """Calculate a spam score for the email (0-1, lower is better)."""
        score = 0.0
        full_text = (body + " " + subject).lower()
        
        # Check for spam triggers
        for trigger in self.SPAM_TRIGGERS:
            if trigger in full_text:
                score += 0.15
        
        # Check for all caps words
        caps_words = sum(1 for word in body.split() if word.isupper() and len(word) > 2)
        score += caps_words * 0.05
        
        # Check for exclamation marks
        exclamation_count = body.count("!") + subject.count("!")
        score += exclamation_count * 0.05
        
        # Check for URLs (not always bad, but can be)
        if "http" in full_text or "www." in full_text:
            score += 0.1
        
        # Penalize very short or very long emails
        word_count = len(body.split())
        if word_count < 30:
            score += 0.1
        elif word_count > 200:
            score += 0.15

        return min(score, 1.0)

    async def regenerate_if_spammy(
        self,
        email: GeneratedEmail,
        recipient_name: str,
        recipient_email: str,
        company: str | None,
        role: str | None,
        resume_summary: str,
        resume_skills: list[str],
        target_roles: list[str],
        sender_name: str,
        max_attempts: int = 3
    ) -> GeneratedEmail:
        """Regenerate email if spam score is too high."""
        
        if email.spam_score <= 0.3:
            return email
        
        for _ in range(max_attempts):
            email = await self.generate_email(
                recipient_name=recipient_name,
                recipient_email=recipient_email,
                company=company,
                role=role,
                resume_summary=resume_summary,
                resume_skills=resume_skills,
                target_roles=target_roles,
                sender_name=sender_name
            )
            if email.spam_score <= 0.3:
                return email
        
        return email  # Return best effort


# Create instance when needed (not at module load)
def get_email_generator():
    return EmailGeneratorService()

email_generator = EmailGeneratorService()
