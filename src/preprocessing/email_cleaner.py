import re
import html

def clean_text(text: str) -> str:
    if not text:
        return ""

    # Decode HTML entities
    text = html.unescape(text)

    # Normalize capitalization
    text = text.lower()

    #  Replace URLs with a recognizable token
    text = re.sub(r"https?://[^\s<>]+", " URL ", text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)
    
    return text.strip()

def clean_email(message: dict) -> dict:
    cleaned = message.copy()

    cleaned["clean_subject"] = clean_text(
        message.get("subject", "")
    )

    cleaned["clean_body"] = clean_text(
        message.get("body", "")
    )

    return cleaned