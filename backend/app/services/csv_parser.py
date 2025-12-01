import csv
import io
from dataclasses import dataclass
from email_validator import validate_email, EmailNotValidError


@dataclass
class CSVParseResult:
    valid_recipients: list[dict]
    invalid_rows: list[dict]
    errors: list[str]
    duplicates_removed: int


class CSVParserService:
    """Parse and validate CSV files with recruiter data."""

    REQUIRED_COLUMNS = {"name", "email"}
    OPTIONAL_COLUMNS = {"company", "role"}
    
    # Disposable email domains to reject
    DISPOSABLE_DOMAINS = {
        "tempmail.com", "throwaway.com", "mailinator.com",
        "guerrillamail.com", "10minutemail.com", "temp-mail.org"
    }

    def parse(self, file_content: bytes) -> CSVParseResult:
        """Parse CSV content and validate rows."""
        try:
            content = file_content.decode("utf-8")
        except UnicodeDecodeError:
            content = file_content.decode("latin-1")

        reader = csv.DictReader(io.StringIO(content))
        
        # Validate headers
        headers = set(reader.fieldnames or [])
        missing = self.REQUIRED_COLUMNS - headers
        if missing:
            return CSVParseResult(
                valid_recipients=[],
                invalid_rows=[],
                errors=[f"Missing required columns: {', '.join(missing)}"],
                duplicates_removed=0
            )

        valid_recipients = []
        invalid_rows = []
        errors = []
        seen_emails = set()
        duplicates = 0

        for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
            email = row.get("email", "").strip().lower()
            name = row.get("name", "").strip()
            company = row.get("company", "").strip() or None
            role = row.get("role", "").strip() or None

            # Validate name
            if not name:
                invalid_rows.append(row)
                errors.append(f"Row {row_num}: Missing name")
                continue

            # Validate and normalize email
            try:
                validated = validate_email(email, check_deliverability=False)
                email = validated.normalized
            except EmailNotValidError as e:
                invalid_rows.append(row)
                errors.append(f"Row {row_num}: Invalid email - {str(e)}")
                continue

            # Check for disposable email
            domain = email.split("@")[1]
            if domain in self.DISPOSABLE_DOMAINS:
                invalid_rows.append(row)
                errors.append(f"Row {row_num}: Disposable email domain not allowed")
                continue

            # Check for duplicates
            if email in seen_emails:
                duplicates += 1
                continue
            seen_emails.add(email)

            valid_recipients.append({
                "name": name,
                "email": email,
                "company": company,
                "role": role
            })

        return CSVParseResult(
            valid_recipients=valid_recipients,
            invalid_rows=invalid_rows,
            errors=errors[:10],  # Limit errors to first 10
            duplicates_removed=duplicates
        )


csv_parser = CSVParserService()
