import argparse
import json
import subprocess

from collections import Counter
from getpass import getpass
from pathlib import Path

from src.ingestion.email_reader import EmailReader
from src.sorting.email_sorter import EmailSorter


PROJECT_ROOT = Path(__file__).resolve().parent


def log_event(result: dict) -> bool:
    process = subprocess.run(
        ["npm", "run", "--silent", "logger"],
        input=json.dumps(result),
        text=True,
        capture_output=True,
        cwd=PROJECT_ROOT,
        timeout=30
    )

    if process.returncode != 0:
        raise RuntimeError("TypeScript logger failed")

    response = json.loads(process.stdout)

    if not response.get("success"):
        raise RuntimeError("Event logging failed")

    return response["logged"]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI-powered email classification "
                    "and security detection"
    )

    parser.add_argument(
        "--host",
        default="imap.gmail.com"
    )

    parser.add_argument(
        "--folder",
        default="INBOX"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=10
    )

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be greater than zero")

    print("\n====================================")
    print("            EMAILSORTER")
    print("    ZeroPower-X Consulting LLC")
    print("====================================")

    username = input("Email address: ").strip()
    password = getpass("App password: ")

    sorter = EmailSorter(
        model_path=str(
            PROJECT_ROOT / "models/email_classifier.pt"
        )
    )

    print("\nProcessing device:", sorter.classifier.device)

    reader = EmailReader(
        host=args.host,
        username=username,
        password=password
    )

    try:
        print("\nConnecting to email server...")

        reader.connect()

        print("Connection successful.")
        print("Retrieving emails...")

        messages = reader.fetch_emails(
            folder=args.folder,
            limit=args.limit
        )

    finally:
        reader.disconnect()

    print(f"Retrieved {len(messages)} emails.")

    categories = Counter()
    logged_events = 0
    logging_errors = 0

    for index, message in enumerate(messages, start=1):
        result = sorter.sort_email(message)

        category = result["category"]

        categories[category] += 1

        print(f"\nEmail {index}/{len(messages)}")
        print("Category:", category.upper())
        print("Reason:", result["reason"])

        print(
            "AI spam score:",
            f"{result['classification']['spam_probability']:.2%}"
        )

        print(
            "Security risk:",
            result["security"]["risk_level"]
        )

        if category != "inbox":
            try:
                if log_event(result):
                    logged_events += 1

            except (
                RuntimeError,
                ValueError,
                OSError,
                subprocess.SubprocessError
            ):
                logging_errors += 1
                print("Warning: Event logging failed.")

    print("\n====================================")
    print("         PROCESSING SUMMARY")
    print("====================================")

    print("Total processed:", len(messages))
    print("Inbox:", categories["inbox"])
    print("Review:", categories["review"])
    print("Spam:", categories["spam"])
    print("Suspected phishing:", categories["phishing"])
    print("Logged events:", logged_events)
    print("Logging errors:", logging_errors)

    print("\nProcessing complete.")
    print("No emails were moved or deleted.")

    print("Run 'npm run report' to view event statistics.")

    if logging_errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
