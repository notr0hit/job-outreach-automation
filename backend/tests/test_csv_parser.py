import pytest
from app.services.csv_parser import csv_parser


class TestCSVParser:
    def test_parse_valid_csv(self):
        csv_content = b"name,email,company,role\nJohn Doe,john@google.com,Google,Recruiter"
        result = csv_parser.parse(csv_content)
        
        assert len(result.valid_recipients) == 1
        assert result.valid_recipients[0]["name"] == "John Doe"
        assert result.valid_recipients[0]["email"] == "john@google.com"
        assert result.valid_recipients[0]["company"] == "Google"
        assert result.duplicates_removed == 0

    def test_parse_invalid_email(self):
        csv_content = b"name,email,company,role\nJohn Doe,invalid-email,Google,Recruiter"
        result = csv_parser.parse(csv_content)
        
        assert len(result.valid_recipients) == 0
        assert len(result.invalid_rows) == 1
        assert len(result.errors) > 0

    def test_parse_duplicate_emails(self):
        csv_content = b"name,email,company,role\nJohn Doe,john@google.com,Google,Recruiter\nJohn Doe,john@google.com,Google,Recruiter"
        result = csv_parser.parse(csv_content)
        
        assert len(result.valid_recipients) == 1
        assert result.duplicates_removed == 1

    def test_parse_missing_required_columns(self):
        csv_content = b"name,company\nJohn Doe,Google"
        result = csv_parser.parse(csv_content)
        
        assert len(result.valid_recipients) == 0
        assert "Missing required columns" in result.errors[0]

    def test_parse_disposable_email(self):
        csv_content = b"name,email,company,role\nJohn Doe,john@tempmail.com,Google,Recruiter"
        result = csv_parser.parse(csv_content)
        
        assert len(result.valid_recipients) == 0
        assert "Disposable email" in result.errors[0]
