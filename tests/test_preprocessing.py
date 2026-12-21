import pandas as pd

from src.preprocessing.email_cleaner import (
    clean_text,
    clean_email
)

from src.preprocessing.data_processor import process_emails


def test_lowercase_conversion():
    assert clean_text("HELLO WORLD") == "hello world"


def test_html_removal():
    assert clean_text("<p>Hello World</p>") == "hello world"


def test_html_entity_decoding():
    assert clean_text("Terms &amp; Conditions") == (
        "terms & conditions"
    )


def test_url_replacement():
    result = clean_text("Visit https://example.com")

    assert result == "visit URL"
    assert "https://" not in result


def test_whitespace_normalization():
    result = clean_text("  Hello \n\t World  ")

    assert result == "hello world"


def test_empty_text():
    assert clean_text("") == ""


def test_clean_email():
    message = {
        "subject": "TEAM MEETING",
        "body": "<p>Meeting on Monday</p>",
        "sender": "manager@example.com"
    }

    result = clean_email(message)

    assert result["clean_subject"] == "team meeting"
    assert result["clean_body"] == "meeting on monday"
    assert result["sender"] == message["sender"]


def test_original_email_preserved():
    message = {
        "subject": "TEST MESSAGE",
        "body": "Visit https://example.com"
    }

    original = message.copy()

    clean_email(message)

    assert message == original
    assert "clean_subject" not in message
    assert "clean_body" not in message


def test_process_emails():
    messages = [
        {
            "subject": "Team meeting",
            "body": "Meeting on Monday"
        },
        {
            "subject": "Free cash",
            "body": "Claim your reward"
        }
    ]

    result = process_emails(messages)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2

    assert "text" in result.columns
    assert "word_count" in result.columns
    assert "character_count" in result.columns


def test_word_count():
    messages = [
        {
            "subject": "Team meeting",
            "body": "Meeting on Monday"
        }
    ]

    result = process_emails(messages)

    assert result.iloc[0]["word_count"] == 5


def test_character_count():
    messages = [
        {
            "subject": "Hello",
            "body": "World"
        }
    ]

    result = process_emails(messages)

    assert result.iloc[0]["character_count"] == 11


def test_combined_text():
    messages = [
        {
            "subject": "HELLO",
            "body": "<p>WORLD</p>"
        }
    ]

    result = process_emails(messages)

    assert result.iloc[0]["text"] == "hello world"


def test_empty_dataset():
    result = process_emails([])

    assert isinstance(result, pd.DataFrame)
    assert result.empty
