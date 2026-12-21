import pytest

from src.security.link_analyzer import LinkAnalyzer
from src.security.phishing_detector import PhishingDetector
from src.security.security_scanner import SecurityScanner


@pytest.fixture
def analyzer():
    return LinkAnalyzer()


@pytest.fixture
def detector():
    return PhishingDetector()


@pytest.fixture
def scanner():
    return SecurityScanner()


def test_normal_https_link(analyzer):
    result = analyzer.analyze_link(
        "https://example.com"
    )

    assert result["suspicious"] is False
    assert result["risk_score"] == 0


def test_unencrypted_http(analyzer):
    result = analyzer.analyze_link(
        "http://example.com"
    )

    assert result["suspicious"] is True
    assert "Unencrypted HTTP connection" in result["indicators"]


def test_ip_based_url(analyzer):
    result = analyzer.analyze_link(
        "http://192.0.2.10/login"
    )

    assert "IP-based URL" in result["indicators"]
    assert result["risk_score"] == 2


def test_url_shortener(analyzer):
    result = analyzer.analyze_link(
        "https://bit.ly/example"
    )

    assert "URL shortening service" in result["indicators"]


def test_punycode_domain(analyzer):
    result = analyzer.analyze_link(
        "https://xn--example.test"
    )

    assert "Punycode domain" in result["indicators"]


def test_embedded_credentials(analyzer):
    result = analyzer.analyze_link(
        "https://example.com@other.example"
    )

    assert "Embedded credentials" in result["indicators"]
    assert result["hostname"] == "other.example"


def test_suspicious_domain(analyzer):
    result = analyzer.analyze_link(
        "https://verify-account.example"
    )

    assert "Suspicious domain keywords" in result["indicators"]


def test_excessively_long_url(analyzer):
    result = analyzer.analyze_link(
        "https://example.com/" + "a" * 210
    )

    assert "Excessively long URL" in result["indicators"]


def test_duplicate_links(analyzer):
    links = analyzer.extract_links(
        "https://example.com https://example.com"
    )

    assert links == ["https://example.com"]


def test_no_links(analyzer):
    assert analyzer.extract_links("Hello world") == []


def test_malformed_url(analyzer):
    result = analyzer.analyze_link(
        "https://[invalid"
    )

    assert result["suspicious"] is True
    assert "Malformed URL" in result["indicators"]


def test_normal_email(detector):
    result = detector.analyze({
        "subject": "Team meeting",
        "body": "Our meeting is scheduled for Monday.",
        "sender": "manager@example.com",
        "headers": []
    })

    assert result["risk_score"] == 0
    assert result["risk_level"] == "none"


def test_urgency_detection(detector):
    result = detector.analyze({
        "subject": "Urgent",
        "body": "Please respond immediately."
    })

    assert "Urgency" in result["indicators"]
    assert result["risk_level"] == "low"


def test_credential_request(detector):
    result = detector.analyze({
        "body": "Verify your account."
    })

    assert "Credential request" in result["indicators"]
    assert result["risk_score"] == 3
    assert result["risk_level"] == "medium"


def test_financial_request(detector):
    result = detector.analyze({
        "body": "Payment required."
    })

    assert "Financial request" in result["indicators"]
    assert result["risk_score"] == 2


def test_threatening_language(detector):
    result = detector.analyze({
        "body": "Your account will be closed."
    })

    assert "Threatening language" in result["indicators"]


def test_unsolicited_reward(detector):
    result = detector.analyze({
        "body": "You have won. Claim your prize."
    })

    assert "Unsolicited reward" in result["indicators"]


def test_reply_to_mismatch(detector):
    result = detector.analyze({
        "sender": "support@example.com",
        "headers": [
            ("Reply-To", "support@other.example")
        ]
    })

    assert "Reply-To mismatch" in result["indicators"]
    assert result["risk_score"] == 2


def test_matching_reply_to(detector):
    result = detector.analyze({
        "sender": "support@example.com",
        "headers": [
            ("Reply-To", "help@example.com")
        ]
    })

    assert "Reply-To mismatch" not in result["indicators"]
    assert result["risk_score"] == 0


def test_combined_security_scan(scanner):
    result = scanner.scan({
        "subject": "Urgent account warning",
        "body": (
            "Verify your account immediately. "
            "Visit http://192.0.2.10/login"
        ),
        "sender": "support@example.com",
        "headers": [
            ("Reply-To", "support@other.example")
        ]
    })

    assert result["link_score"] == 2
    assert result["phishing_score"] == 6
    assert result["risk_score"] == 8
    assert result["risk_level"] == "high"


def test_link_score_inflation(scanner):
    message = {
        "subject": "Monthly newsletter",
        "body": " ".join(
            f"https://example.com/{'a' * 210}/{i}"
            for i in range(20)
        ),
        "sender": "newsletter@example.com",
        "headers": []
    }

    result = scanner.scan(message)

    assert result["total_links"] == 20
    assert result["suspicious_links"] == 20
    assert result["link_score"] == 1
    assert result["risk_score"] == 1
    assert result["risk_level"] == "low"


def test_empty_security_scan(scanner):
    result = scanner.scan({})

    assert result["risk_score"] == 0
    assert result["risk_level"] == "none"
    assert result["suspicious"] is False


def test_batch_security_scan(scanner):
    results = scanner.scan_batch([
        {"body": "Hello world"},
        {"body": "Verify your account"}
    ])

    assert len(results) == 2
    assert results[0]["risk_level"] == "none"
    assert results[1]["risk_level"] == "medium"


def test_empty_security_batch(scanner):
    assert scanner.scan_batch([]) == []
