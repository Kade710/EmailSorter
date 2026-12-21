import re
import ipaddress

from urllib.parse import urlparse


class LinkAnalyzer:
    SHORTENERS = {
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "goo.gl",
        "ow.ly",
        "is.gd",
        "buff.ly",
        "cutt.ly"
    }

    SUSPICIOUS_KEYWORDS = {
        "verify",
        "secure",
        "login",
        "password",
        "account",
        "update",
        "wallet",
        "payment"
    }

    def extract_links(self, text: str) -> list[str]:
        links = re.findall(
            r'https?://[^\s<>"\']+',
            text,
            flags=re.IGNORECASE
        )

        return list(dict.fromkeys(
            link.rstrip(".,;!?)")
            for link in links
        ))

    def is_ip_address(self, hostname: str) -> bool:
        try:
            ipaddress.ip_address(hostname)
            return True

        except ValueError:
            return False

    def analyze_link(self, url: str) -> dict:
        indicators = []

        try:
            parsed = urlparse(url)
            hostname = parsed.hostname or ""

        except ValueError:
            return {
                "url": url,
                "hostname": "",
                "suspicious": True,
                "risk_score": 3,
                "indicators": ["Malformed URL"]
            }

        if not hostname:
            indicators.append("Missing hostname")

        if parsed.scheme.lower() == "http":
            indicators.append("Unencrypted HTTP connection")

        if self.is_ip_address(hostname):
            indicators.append("IP-based URL")

        if hostname in self.SHORTENERS:
            indicators.append("URL shortening service")

        if any(
            part.startswith("xn--")
            for part in hostname.split(".")
        ):
            indicators.append("Punycode domain")

        if parsed.username is not None:
            indicators.append("Embedded credentials")

        if len(url) > 200:
            indicators.append("Excessively long URL")

        keywords = set(re.findall(
            r"[a-z]+",
            hostname.lower()
        ))

        if keywords & self.SUSPICIOUS_KEYWORDS:
            indicators.append("Suspicious domain keywords")

        risk_score = len(indicators)

        return {
            "url": url,
            "hostname": hostname,
            "suspicious": risk_score > 0,
            "risk_score": risk_score,
            "indicators": indicators
        }

    def analyze_text(self, text: str) -> list[dict]:
        links = self.extract_links(text)

        return [
            self.analyze_link(link)
            for link in links
        ]
