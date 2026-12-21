import json
import shutil
import subprocess
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def workspace(tmp_path):
    if shutil.which("node") is None:
        pytest.skip("Node.js is not installed")

    tsx = PROJECT_ROOT / "node_modules/.bin/tsx"

    if not tsx.exists():
        pytest.skip("TypeScript dependencies are not installed")

    return tmp_path, tsx


@pytest.fixture
def sample_result():
    return {
        "message_id": "<private@example.com>",
        "uid": "123",
        "sender": "private@example.com",
        "subject": "Private subject",
        "category": "phishing",
        "reason": "High security risk",
        "classification": {
            "label": "spam",
            "class_id": 1,
            "confidence": 0.98,
            "spam_probability": 0.98,
            "ham_probability": 0.02
        },
        "security": {
            "suspicious": True,
            "risk_level": "high",
            "risk_score": 8,
            "total_links": 1,
            "suspicious_links": 1,
            "link_score": 2,
            "phishing_score": 6,
            "link_results": [
                {
                    "url": "http://192.0.2.10/login",
                    "hostname": "192.0.2.10",
                    "suspicious": True,
                    "risk_score": 2,
                    "indicators": [
                        "Unencrypted HTTP connection",
                        "IP-based URL"
                    ]
                }
            ],
            "phishing_results": {
                "suspicious": True,
                "risk_score": 6,
                "risk_level": "high",
                "indicators": [
                    "Urgency",
                    "Credential request",
                    "Reply-To mismatch"
                ]
            }
        }
    }


def run_logger(workspace, payload):
    directory, tsx = workspace

    return subprocess.run(
        [
            str(tsx),
            str(PROJECT_ROOT / "typescript/logger.ts")
        ],
        input=payload,
        text=True,
        capture_output=True,
        cwd=directory,
        timeout=30
    )


def read_entries(workspace):
    directory, _ = workspace
    path = directory / "logs/spam.jsonl"

    if not path.exists():
        return []

    return [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]


def test_python_typescript_communication(
    workspace,
    sample_result
):
    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode == 0, process.stderr

    response = json.loads(process.stdout)

    assert response["success"] is True
    assert response["logged"] is True
    assert response["event_id"]


def test_log_entry_storage(workspace, sample_result):
    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode == 0

    entries = read_entries(workspace)

    assert len(entries) == 1
    assert entries[0]["category"] == "phishing"
    assert entries[0]["risk_score"] == 8
    assert entries[0]["spam_probability"] == 0.98


def test_inbox_not_logged(workspace, sample_result):
    sample_result["category"] = "inbox"

    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode == 0

    response = json.loads(process.stdout)

    assert response["logged"] is False
    assert read_entries(workspace) == []


def test_private_metadata_excluded(
    workspace,
    sample_result
):
    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode == 0

    entry = read_entries(workspace)[0]

    private_fields = {
        "sender",
        "recipient",
        "subject",
        "body",
        "message_id",
        "uid",
        "headers",
        "url"
    }

    assert private_fields.isdisjoint(entry.keys())

    serialized = json.dumps(entry)

    assert "private@example.com" not in serialized
    assert "Private subject" not in serialized
    assert "http://192.0.2.10/login" not in serialized


def test_invalid_json_rejected(workspace):
    process = run_logger(
        workspace,
        "invalid json"
    )

    assert process.returncode != 0
    assert read_entries(workspace) == []


def test_invalid_category_rejected(
    workspace,
    sample_result
):
    sample_result["category"] = "invalid"

    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode != 0
    assert read_entries(workspace) == []


def test_invalid_probability_rejected(
    workspace,
    sample_result
):
    sample_result["classification"][
        "spam_probability"
    ] = 1.5

    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode != 0
    assert read_entries(workspace) == []


def test_multiple_log_entries(
    workspace,
    sample_result
):
    for _ in range(2):
        process = run_logger(
            workspace,
            json.dumps(sample_result)
        )

        assert process.returncode == 0

    entries = read_entries(workspace)

    assert len(entries) == 2

    assert (
        entries[0]["event_id"]
        != entries[1]["event_id"]
    )


def test_dashboard_reporting(
    workspace,
    sample_result
):
    process = run_logger(
        workspace,
        json.dumps(sample_result)
    )

    assert process.returncode == 0

    directory, tsx = workspace

    report = subprocess.run(
        [
            str(tsx),
            str(PROJECT_ROOT / "typescript/dashboard.ts")
        ],
        text=True,
        capture_output=True,
        cwd=directory,
        timeout=30
    )

    assert report.returncode == 0, report.stderr
    assert "Total logged events: 1" in report.stdout
    assert "Invalid entries: 0" in report.stdout
    assert "Phishing: 1" in report.stdout
    assert "High: 1" in report.stdout
