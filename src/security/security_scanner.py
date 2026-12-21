from .link_analyzer import LinkAnalyzer
from .phishing_detector import PhishingDetector


class SecurityScanner:
    def __init__(self):
        self.link_analyzer = LinkAnalyzer()
        self.phishing_detector = PhishingDetector()

    def scan(self, message: dict) -> dict:
        subject = message.get("subject", "")
        body = message.get("body", "")

        text = f"{subject} {body}"

        links = self.link_analyzer.analyze_text(text)

        phishing = self.phishing_detector.analyze(
            message
        )

        suspicious_links = [
            link for link in links
            if link["suspicious"]
        ]

        link_score = max(
            (
                link["risk_score"]
                for link in suspicious_links
            ),
            default=0
        )

        phishing_score = phishing["risk_score"]

        total_score = link_score + phishing_score

        if total_score >= 5:
            risk_level = "high"

        elif total_score >= 2:
            risk_level = "medium"

        elif total_score >= 1:
            risk_level = "low"

        else:
            risk_level = "none"

        return {
            "suspicious": total_score > 0,
            "risk_score": total_score,
            "risk_level": risk_level,
            "total_links": len(links),
            "suspicious_links": len(suspicious_links),
            "link_score": link_score,
            "phishing_score": phishing_score,
            "link_results": links,
            "phishing_results": phishing
        }

    def scan_batch(
        self,
        messages: list[dict]
    ) -> list[dict]:

        return [
            self.scan(message)
            for message in messages
        ]
