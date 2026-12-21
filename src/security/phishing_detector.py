import re

from email.utils import parseaddr


class PhishingDetector:
    PATTERNS = {
        "Urgency": (
            r"\b(act now|urgent|immediately|"
            r"within 24 hours|final warning)\b"
        ),

        "Credential request": (
            r"\b(verify your account|confirm your password|"
            r"enter your password|update your credentials|"
            r"provide your login)\b"
        ),

        "Financial request": (
            r"\b(wire transfer|bank account details|"
            r"gift cards|payment required|"
            r"credit card number)\b"
        ),

        "Threatening language": (
            r"\b(account suspended|account terminated|"
            r"account will be closed|legal action|"
            r"account locked)\b"
        ),

        "Unsolicited reward": (
            r"\b(you have won|claim your prize|"
            r"lottery winner|claim your reward)\b"
        )
    }

    WEIGHTS = {
        "Urgency": 1,
        "Credential request": 3,
        "Financial request": 2,
        "Threatening language": 2,
        "Unsolicited reward": 2,
        "Reply-To mismatch": 2
    }

    def extract_domain(self, address: str) -> str:
        _, parsed_address = parseaddr(address)

        if "@" not in parsed_address:
            return ""

        return parsed_address.rsplit("@", 1)[1].lower()

    def analyze(self, message: dict) -> dict:
        indicators = []

        subject = message.get("subject", "")
        body = message.get("body", "")

        text = f"{subject} {body}".lower()

        for indicator, pattern in self.PATTERNS.items():
            if re.search(pattern, text):
                indicators.append(indicator)

        headers = {
            key.lower(): value
            for key, value in message.get("headers", [])
        }

        sender_domain = self.extract_domain(
            message.get("sender", "")
        )

        reply_domain = self.extract_domain(
            headers.get("reply-to", "")
        )

        if (
            sender_domain
            and reply_domain
            and sender_domain != reply_domain
        ):
            indicators.append("Reply-To mismatch")

        risk_score = sum(
            self.WEIGHTS[indicator]
            for indicator in indicators
        )

        if risk_score >= 5:
            risk_level = "high"

        elif risk_score >= 2:
            risk_level = "medium"

        elif risk_score >= 1:
            risk_level = "low"

        else:
            risk_level = "none"

        return {
            "suspicious": risk_score > 0,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "indicators": indicators
        }
