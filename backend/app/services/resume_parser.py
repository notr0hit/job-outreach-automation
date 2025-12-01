import json
import re
from dataclasses import dataclass
import fitz  # PyMuPDF


@dataclass
class ResumeData:
    raw_text: str
    summary: str
    skills: list[str]
    years_experience: int | None
    target_roles: list[str]
    companies: list[str]


class ResumeParserService:
    """Extract and analyze resume content from PDF files."""

    # Common skill keywords to look for
    TECH_SKILLS = {
        "python", "java", "javascript", "typescript", "go", "rust", "c++", "c#",
        "react", "angular", "vue", "node.js", "django", "flask", "fastapi", "spring",
        "aws", "gcp", "azure", "docker", "kubernetes", "terraform",
        "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
        "git", "linux", "rest", "graphql", "microservices",
        "machine learning", "deep learning", "nlp", "data science"
    }

    def extract_text_from_pdf(self, pdf_content: bytes) -> str:
        """Extract text from PDF bytes using PyMuPDF."""
        doc = fitz.open(stream=pdf_content, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text

    def extract_skills(self, text: str) -> list[str]:
        """Extract technical skills from resume text."""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.TECH_SKILLS:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        # Also look for skills in a "Skills" section
        skills_section = re.search(
            r"skills[:\s]*([\s\S]*?)(?=\n\n|experience|education|projects|$)",
            text_lower,
            re.IGNORECASE
        )
        if skills_section:
            section_text = skills_section.group(1)
            # Extract comma or bullet-separated items
            skill_items = re.findall(r"[\w\+\#\.]+(?:\s+[\w\+\#\.]+)?", section_text)
            for item in skill_items:
                item = item.strip()
                if len(item) > 2 and item.lower() not in ["and", "the", "with"]:
                    if item.title() not in found_skills:
                        found_skills.append(item.title())

        return found_skills[:20]  # Limit to top 20

    def extract_years_experience(self, text: str) -> int | None:
        """Estimate years of experience from resume."""
        # Look for explicit mentions
        patterns = [
            r"(\d+)\+?\s*years?\s*(?:of\s*)?experience",
            r"experience[:\s]*(\d+)\+?\s*years?",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        # Count job entries as fallback
        job_patterns = [
            r"(\d{4})\s*[-–]\s*(?:present|\d{4})",
        ]
        years = set()
        for pattern in job_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            years.update(int(y) for y in matches if 1990 < int(y) < 2030)
        
        if len(years) >= 2:
            return max(years) - min(years)
        
        return None

    def extract_companies(self, text: str) -> list[str]:
        """Extract company names from experience section."""
        # Common patterns for company mentions
        companies = []
        
        # Look for patterns like "Company Name | Role" or "Company Name - Role"
        company_patterns = [
            r"^([A-Z][A-Za-z\s&\.]+)(?:\s*[|–-]\s*)",
            r"at\s+([A-Z][A-Za-z\s&\.]+)",
        ]
        
        for pattern in company_patterns:
            matches = re.findall(pattern, text, re.MULTILINE)
            for match in matches:
                company = match.strip()
                if len(company) > 2 and company not in companies:
                    companies.append(company)
        
        return companies[:10]

    def extract_target_roles(self, text: str) -> list[str]:
        """Infer target roles from resume content."""
        text_lower = text.lower()
        
        role_keywords = {
            "backend engineer": ["backend", "server", "api", "python", "java", "go"],
            "frontend engineer": ["frontend", "react", "angular", "vue", "ui", "ux"],
            "full stack engineer": ["full stack", "fullstack", "frontend", "backend"],
            "data engineer": ["data engineer", "etl", "data pipeline", "spark"],
            "data scientist": ["data science", "machine learning", "ml", "analytics"],
            "devops engineer": ["devops", "sre", "kubernetes", "terraform", "ci/cd"],
            "mobile developer": ["ios", "android", "react native", "flutter"],
        }
        
        roles = []
        for role, keywords in role_keywords.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score >= 2:
                roles.append(role.title())
        
        return roles if roles else ["Software Engineer"]

    def generate_summary(self, text: str, skills: list[str], years_exp: int | None) -> str:
        """Generate a brief profile summary."""
        exp_text = f"{years_exp} years" if years_exp else "several years"
        top_skills = ", ".join(skills[:5]) if skills else "software development"
        
        return f"Experienced software professional with {exp_text} of experience. " \
               f"Strong expertise in {top_skills}."

    def parse(self, pdf_content: bytes) -> ResumeData:
        """Main method to parse resume and extract all data."""
        raw_text = self.extract_text_from_pdf(pdf_content)
        skills = self.extract_skills(raw_text)
        years_exp = self.extract_years_experience(raw_text)
        companies = self.extract_companies(raw_text)
        target_roles = self.extract_target_roles(raw_text)
        summary = self.generate_summary(raw_text, skills, years_exp)

        return ResumeData(
            raw_text=raw_text,
            summary=summary,
            skills=skills,
            years_experience=years_exp,
            target_roles=target_roles,
            companies=companies
        )


resume_parser = ResumeParserService()
