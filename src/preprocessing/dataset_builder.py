from pathlib import Path

import pandas as pd

from ..ingestion.email_parser import parse_email_file
from .data_processor import process_emails


class DatasetBuilder:
    def __init__(
        self,
        raw_path: str = "datasets/raw",
        output_path: str = "datasets/processed"
    ):
        self.raw_path = Path(raw_path)
        self.output_path = Path(output_path)

    def load_emails(self) -> pd.DataFrame:
        emails = []

        categories = {
            "ham": 0,
            "spam": 1
        }

        for category, label in categories.items():
            directory = self.raw_path / category

            for path in sorted(directory.iterdir()):
                if not path.is_file():
                    continue

                if not path.name[0].isdigit():
                    continue

                try:
                    message = parse_email_file(path)
                    message["label"] = label
                    emails.append(message)

                except Exception as error:
                    print(f"Failed to parse {path.name}: {error}")

        if not emails:
            raise ValueError("No emails were loaded")

        dataframe = process_emails(emails)

        dataframe = dataframe[["text", "label"]]

        dataframe = dataframe[
            dataframe["text"].str.strip().ne("")
        ]

        # Remove conflicting labels for identical text.
        conflicts = dataframe.groupby("text")[
            "label"
        ].transform("nunique")

        dataframe = dataframe[conflicts == 1]

        dataframe = dataframe.drop_duplicates(
            subset=["text"]
        )

        return dataframe.reset_index(drop=True)

    def split_dataset(
        self,
        dataframe: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

        train_parts = []
        validation_parts = []
        test_parts = []

        for label in (0, 1):
            group = dataframe[
                dataframe["label"] == label
            ].sample(
                frac=1,
                random_state=42
            )

            train_end = int(len(group) * 0.8)
            validation_end = int(len(group) * 0.9)

            train_parts.append(
                group.iloc[:train_end]
            )

            validation_parts.append(
                group.iloc[train_end:validation_end]
            )

            test_parts.append(
                group.iloc[validation_end:]
            )

        train = pd.concat(train_parts).sample(
            frac=1,
            random_state=42
        ).reset_index(drop=True)

        validation = pd.concat(validation_parts).sample(
            frac=1,
            random_state=42
        ).reset_index(drop=True)

        test = pd.concat(test_parts).sample(
            frac=1,
            random_state=42
        ).reset_index(drop=True)

        return train, validation, test

    def build(self) -> dict:
        dataframe = self.load_emails()

        train, validation, test = self.split_dataset(
            dataframe
        )

        self.output_path.mkdir(
            parents=True,
            exist_ok=True
        )

        train.to_csv(
            self.output_path / "train.csv",
            index=False
        )

        validation.to_csv(
            self.output_path / "validation.csv",
            index=False
        )

        test.to_csv(
            self.output_path / "test.csv",
            index=False
        )

        return {
            "total": len(dataframe),
            "ham": int((dataframe["label"] == 0).sum()),
            "spam": int((dataframe["label"] == 1).sum()),
            "train": len(train),
            "validation": len(validation),
            "test": len(test)
        }
