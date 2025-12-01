import pytest
from app.services.email_generator import EmailGeneratorService


class TestSpamScoring:
    def test_clean_email_low_score(self):
        service = EmailGeneratorService()
        
        subject = "Quick question about backend role"
        body = """Hi John,

I noticed Google is expanding the Cloud team and wanted to reach out. 
I have 3 years of experience with Python and AWS, and I think my 
background could be a good fit.

Would you be open to a quick chat?

Best,
Rohit"""
        
        score = service._calculate_spam_score(body, subject)
        assert score < 0.3

    def test_spammy_email_high_score(self):
        service = EmailGeneratorService()
        
        subject = "ACT NOW! AMAZING OPPORTUNITY!!!"
        body = """Dear Sir/Madam,

I hope this email finds you well! I am writing to inquire about 
GUARANTEED positions at your company!!!

Click here: http://spam-link.com

Best,
Rohit"""
        
        score = service._calculate_spam_score(body, subject)
        assert score > 0.3
