import pytest
import torch

from src.classification.tokenizer import EmailTokenizer
from src.classification.trainer import EmailTrainer
from src.sorting.email_sorter import EmailSorter


@pytest.fixture
def sorter(tmp_path, monkeypatch):
    monkeypatch.setattr(
        torch.cuda,
        "is_available",
        lambda: False
    )

    torch.manual_seed(42)

    texts = [
        "team meeting monday",
        "project status update",
        "free cash reward",
        "claim free money"
    ]

    labels = [0, 0, 1, 1]

    tokenizer = EmailTokenizer(max_vocab_size=100)
    tokenizer.fit(texts)

    trainer = EmailTrainer(tokenizer)

    trainer.train(
        texts,
        labels,
        epochs=3,
        batch_size=2
    )

    checkpoint = tmp_path / "classifier.pt"

    trainer.save(str(checkpoint))

    return EmailSorter(model_path=str(checkpoint))


@pytest.mark.parametrize(
    "probability,risk,expected",
    [
        (0.10, "none", "inbox"),
        (0.10, "low", "inbox"),
        (0.70, "none", "review"),
        (0.98, "none", "spam"),
        (0.98, "medium", "review"),
        (0.10, "medium", "review"),
        (0.10, "high", "phishing"),
        (0.98, "high", "phishing"),
        (0.50, "none", "review"),
        (0.95, "none", "spam"),
        (0.49, "none", "inbox"),
        (0.94, "none", "review"),
    ]
)
def test_category_decisions(
    sorter,
    probability,
    risk,
    expected
):
    classification = {
        "spam_probability": probability
    }

    security = {
        "risk_level": risk
    }

    category, reason = sorter.decide_category(
        classification,
        security
    )

    assert category == expected
    assert isinstance(reason, str)
    assert reason


@pytest.mark.parametrize(
    "spam_threshold,review_threshold",
    [
        (1.10, 0.50),
        (0.95, -0.10),
        (0.40, 0.50),
    ]
)
def test_invalid_thresholds(
    spam_threshold,
    review_threshold
):
    with pytest.raises(ValueError):
        EmailSorter(
            spam_threshold=spam_threshold,
            review_threshold=review_threshold
        )


def test_sort_email(sorter):
    message = {
        "message_id": "<test@example.com>",
        "uid": "123",
        "sender": "manager@example.com",
        "subject": "Team meeting",
        "body": "Meeting scheduled for Monday.",
        "headers": []
    }

    result = sorter.sort_email(message)

    assert result["message_id"] == message["message_id"]
    assert result["uid"] == message["uid"]
    assert result["sender"] == message["sender"]
    assert result["subject"] == message["subject"]

    assert result["category"] in (
        "inbox",
        "review",
        "spam",
        "phishing"
    )

    assert "classification" in result
    assert "security" in result
    assert "reason" in result


def test_phishing_priority(sorter):
    message = {
        "subject": "Urgent account warning",
        "body": (
            "Verify your account immediately. "
            "Visit http://192.0.2.10/login"
        ),
        "sender": "support@example.com",
        "headers": [
            ("Reply-To", "support@other.example")
        ]
    }

    result = sorter.sort_email(message)

    assert result["category"] == "phishing"
    assert result["security"]["risk_level"] == "high"


def test_original_message_preserved(sorter):
    message = {
        "subject": "TEAM MEETING",
        "body": "Visit https://example.com",
        "headers": []
    }

    original = message.copy()

    sorter.sort_email(message)

    assert message == original


def test_sort_batch(sorter):
    messages = [
        {
            "subject": "Team meeting",
            "body": "Meeting on Monday."
        },
        {
            "subject": "Free cash",
            "body": "Claim your reward."
        }
    ]

    results = sorter.sort_batch(messages)

    assert len(results) == 2
    assert results[0]["subject"] == "Team meeting"
    assert results[1]["subject"] == "Free cash"


def test_empty_batch(sorter):
    assert sorter.sort_batch([]) == []
