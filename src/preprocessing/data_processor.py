import pandas as pd

from .email_cleaner import clean_email

def process_emails(emails: list[dict]) -> pd.DataFrame:
    cleaned_emails = [
        clean_email(message)
        for message in emails
    ]

    dataframe =pd.DataFrame(cleaned_emails)

    if dataframe.empty:
        return dataframe

    dataframe["text"] = (
        dataframe["clean_subject"]
        + " "
        + dataframe["clean_body"]
    ).str.strip()

    dataframe["word_count"] = (
        dataframe["text"].str.split().str.len()
    )

    dataframe["character_count"] =(
        dataframe["text"].str.len()
    )

    return dataframe
