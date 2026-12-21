import email
from email import policy
from pathlib import Path

def parse_email(raw_email: bytes) -> dict:
    message = email.message_from_bytes(
        raw_email,
        policy=policy.default
    )

    body = message.get_body(
        preferencelist=("plain", "html")
    )

    return {
        "message_id": str(message.get("Message-ID", "")),
        "sender": str(message.get("From", "")),
        "recipient": str(message.get("To", "")),
        "subject": str(message.get("Subject", "")),
        "body": decode_body(body) if body is not None else "",
        "headers": [
            (key, str(value))
            for key, value in message.items()
        ]   
    }

def parse_email_file(file_path: str) -> dict:
    raw_email = Path(file_path).read_bytes()
    return parse_email(raw_email)

def decode_body(part) -> str:
    try:
        content = part.get_content()

        if isinstance(content, str):
            return content

    except (LookupError, UnicodeError):
        pass

    payload = part.get_payload(decode=True)

    if payload is None:
        return ""

    charset = part.get_content_charset() or "utf-8"

    try:
        return payload.decode(charset, errors="replace")

    except (LookupError, UnicodeError):
        return payload.decode("utf-8", errors="replace")