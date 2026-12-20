import imaplib
import ssl

from .email_parser import parse_email

class EmailReader:
    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = 993
    ):
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self.connection = None

    def connect(self):
        context = ssl.create_default_context()

        self.connection = imaplib.IMAP4_SSL(
            self.host,
            self.port,
            ssl_context=context,
            timeout=30
        )

        self.connection.login(
            self.username,
            self.password
        )

    def fetch_emails(
            self,
            folder: str = "INBOX",
            limit: int = 10
    ) -> list[dict]:

        if self.connection is None:
            raise RuntimeError("Not Connected")

        if limit <= 0:
            raise ValueError("Limit must be positive")

        status, _ = self.connection.select(
            folder,
            readonly=True
        )

        if status != "OK":
            raise RuntimeError("Unable to select folder")

        status, data = self.connection.uid(
            "search", None, "ALL"
        )

        if status != "OK":
            raise RuntimeError("Email search failed")

        email_ids = data[0].split()[-limit:]
        emails = []

        for email_id in email_ids:
            status, message_data = self.connection.uid(
                "fetch",
                email_id,
                "(BODY.PEEK[])"
            )

            if status != "OK":
                continue

            for item in message_data:
                if isinstance(item, tuple):
                    parsed = parse_email(item[1])
                    parsed["uid"] = email_id.decode()
                    emails.append(parsed)

        return emails

    def disconnect(self):
        if self.connection is not None:
            try:
                self.connection.logout()
            finally:
                self.connection = None