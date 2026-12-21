from ..classification.classifier import EmailClassifier
from ..preprocessing.email_cleaner import clean_email
from ..security.security_scanner import SecurityScanner


class EmailSorter:
    def __init__(
        self,
        model_path: str = "models/email_classifier.pt",
        spam_threshold: float = 0.95,
        review_threshold: float = 0.50
    ):
        if not 0 <= review_threshold <= spam_threshold <= 1:
            raise ValueError("Invalid classification thresholds")

        self.classifier = EmailClassifier(model_path)
        self.security_scanner = SecurityScanner()

        self.spam_threshold = spam_threshold
        self.review_threshold = review_threshold

    def decide_category(
        self,
        classification: dict,
        security: dict
    ) -> tuple[str, str]:

        spam_probability = classification["spam_probability"]
        risk_level = security["risk_level"]

        if risk_level == "high":
            return "phishing", "High security risk"

        if risk_level == "medium":
            return "review", "Medium security risk"

        if spam_probability >= self.spam_threshold:
            return "spam", "High model spam score"

        if spam_probability >= self.review_threshold:
            return "review", "Uncertain spam classification"

        return "inbox", "No significant risk detected"

    def sort_email(self, message: dict) -> dict:
        cleaned = clean_email(message)

        text = (
            cleaned["clean_subject"]
            + " "
            + cleaned["clean_body"]
        ).strip()

        classification = self.classifier.classify(text)

        security = self.security_scanner.scan(message)

        category, reason = self.decide_category(
            classification,
            security
        )

        return {
            "message_id": message.get("message_id", ""),
            "uid": message.get("uid", ""),
            "sender": message.get("sender", ""),
            "subject": message.get("subject", ""),
            "category": category,
            "reason": reason,
            "classification": classification,
            "security": security
        }

    def sort_batch(
        self,
        messages: list[dict]
    ) -> list[dict]:

        return [
            self.sort_email(message)
            for message in messages
        ]
