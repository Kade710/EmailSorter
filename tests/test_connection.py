from getpass import getpass
from src.ingestion.email_reader import EmailReader

def main():
    host = input("IMAP server: ")
    username = input("Email address: ")
    password = getpass("App password: ")

    reader = EmailReader(
        host=host,
        username=username,
        password=password
    )

    try:
        reader.connect()
        print("Connection successful")

        emails = reader.fetch_emails(limit=5)

        for message in emails:
            print("-" * 50)
            print("sender:", message["sender"])
            print("subject:", message["subject"])
            print("UID:", message["uid"])

    except Exception as error:
        print(f"Error: {error}")

    finally:
        reader.disconnect()

if __name__ == "__main__":
    main()