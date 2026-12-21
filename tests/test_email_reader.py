import imaplib
from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.email_reader import EmailReader


@pytest.fixture
def reader():
    return EmailReader(
        host="imap.example.com",
        username="test@example.com",
        password="test-password"
    )


@pytest.fixture
def connection(reader):
    reader.connection = MagicMock()
    return reader.connection


def test_reader_initialization(reader):
    assert reader.host == "imap.example.com"
    assert reader.username == "test@example.com"
    assert reader.port == 993
    assert reader.connection is None


def test_secure_connection(reader):
    with patch(
        "src.ingestion.email_reader.imaplib.IMAP4_SSL"
    ) as mock_imap:

        reader.connect()

        mock_imap.assert_called_once()

        args, kwargs = mock_imap.call_args

        assert args == ("imap.example.com", 993)
        assert kwargs["timeout"] == 30
        assert kwargs["ssl_context"] is not None

        mock_imap.return_value.login.assert_called_once_with(
            "test@example.com",
            "test-password"
        )


def test_authentication_failure(reader):
    with patch(
        "src.ingestion.email_reader.imaplib.IMAP4_SSL"
    ) as mock_imap:

        mock_imap.return_value.login.side_effect = (
            imaplib.IMAP4.error("Authentication failed")
        )

        with pytest.raises(imaplib.IMAP4.error):
            reader.connect()


def test_fetch_without_connection(reader):
    with pytest.raises(RuntimeError, match="Not Connected"):
        reader.fetch_emails()


def test_invalid_limit(reader, connection):
    with pytest.raises(ValueError):
        reader.fetch_emails(limit=0)


def test_readonly_mailbox(reader, connection):
    connection.select.return_value = ("OK", [])
    connection.uid.return_value = ("OK", [b""])

    reader.fetch_emails()

    connection.select.assert_called_once_with(
        "INBOX",
        readonly=True
    )


def test_folder_selection_failure(reader, connection):
    connection.select.return_value = ("NO", [])

    with pytest.raises(
        RuntimeError,
        match="Unable to select folder"
    ):
        reader.fetch_emails()


def test_search_failure(reader, connection):
    connection.select.return_value = ("OK", [])
    connection.uid.return_value = ("NO", [])

    with pytest.raises(
        RuntimeError,
        match="Email search failed"
    ):
        reader.fetch_emails()


def test_empty_mailbox(reader, connection):
    connection.select.return_value = ("OK", [])
    connection.uid.return_value = ("OK", [b""])

    assert reader.fetch_emails() == []


def test_email_retrieval(reader, connection):
    raw_email = (
        b"From: sender@example.com\r\n"
        b"To: test@example.com\r\n"
        b"Subject: Test message\r\n"
        b"\r\n"
        b"Hello from the test server."
    )

    connection.select.return_value = ("OK", [])

    connection.uid.side_effect = [
        ("OK", [b"123"]),
        ("OK", [(b"123", raw_email)])
    ]

    messages = reader.fetch_emails()

    assert len(messages) == 1
    assert messages[0]["uid"] == "123"
    assert messages[0]["subject"] == "Test message"

    connection.uid.assert_any_call(
        "fetch",
        b"123",
        "(BODY.PEEK[])"
    )


def test_email_limit(reader, connection):
    raw_email = b"Subject: Test\r\n\r\nHello"

    connection.select.return_value = ("OK", [])

    connection.uid.side_effect = [
        ("OK", [b"1 2 3 4 5"]),
        ("OK", [(b"4", raw_email)]),
        ("OK", [(b"5", raw_email)])
    ]

    messages = reader.fetch_emails(limit=2)

    assert len(messages) == 2
    assert [message["uid"] for message in messages] == [
        "4", "5"
    ]


def test_failed_fetch_skipped(reader, connection):
    connection.select.return_value = ("OK", [])

    connection.uid.side_effect = [
        ("OK", [b"123"]),
        ("NO", [])
    ]

    assert reader.fetch_emails() == []


def test_disconnect(reader, connection):
    reader.disconnect()

    connection.logout.assert_called_once()
    assert reader.connection is None


def test_disconnect_without_connection(reader):
    reader.disconnect()

    assert reader.connection is None


def test_disconnect_failure_cleanup(reader, connection):
    connection.logout.side_effect = (
        imaplib.IMAP4.error("Logout failed")
    )

    with pytest.raises(imaplib.IMAP4.error):
        reader.disconnect()

    assert reader.connection is None
