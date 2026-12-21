from src.ingestion.email_parser import (
    parse_email,
    parse_email_file
)


def test_parse_email_headers():
    raw_email = (
        b"From: sender@example.com\r\n"
        b"To: recipient@example.com\r\n"
        b"Subject: Team meeting\r\n"
        b"Message-ID: <test-001@example.com>\r\n"
        b"\r\n"
        b"Our meeting is scheduled for Monday."
    )

    result = parse_email(raw_email)

    assert result["sender"] == "sender@example.com"
    assert result["recipient"] == "recipient@example.com"
    assert result["subject"] == "Team meeting"
    assert result["message_id"] == "<test-001@example.com>"


def test_parse_email_body():
    raw_email = (
        b"Subject: Test message\r\n"
        b"\r\n"
        b"Hello from EmailSorter."
    )

    result = parse_email(raw_email)

    assert result["body"].strip() == "Hello from EmailSorter."


def test_missing_headers():
    result = parse_email(b"\r\nTest body")

    assert result["sender"] == ""
    assert result["recipient"] == ""
    assert result["subject"] == ""
    assert result["message_id"] == ""


def test_empty_email():
    result = parse_email(b"")

    assert result["body"] == ""
    assert result["subject"] == ""


def test_unknown_charset():
    raw_email = (
        b"Content-Type: text/plain; "
        b"charset=unknown-8bit\r\n"
        b"\r\n"
        b"Test email content"
    )

    result = parse_email(raw_email)

    assert result["body"].strip() == "Test email content"


def test_parse_email_file(tmp_path):
    email_file = tmp_path / "sample.eml"

    email_file.write_bytes(
        b"Subject: File test\r\n"
        b"\r\n"
        b"Email loaded from a file."
    )

    result = parse_email_file(str(email_file))

    assert result["subject"] == "File test"
    assert result["body"].strip() == "Email loaded from a file."


def test_reply_to_header():
    raw_email = (
        b"From: sender@example.com\r\n"
        b"Reply-To: reply@other.example\r\n"
        b"Subject: Header test\r\n"
        b"\r\n"
        b"Test message."
    )

    result = parse_email(raw_email)

    headers = {
        key.lower(): value
        for key, value in result["headers"]
    }

    assert headers["reply-to"] == "reply@other.example"
