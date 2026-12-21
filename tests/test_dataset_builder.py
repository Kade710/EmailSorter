import pandas as pd
import pytest

from src.preprocessing.dataset_builder import DatasetBuilder


@pytest.fixture
def builder(tmp_path):
    raw_path = tmp_path / "raw"
    output_path = tmp_path / "processed"

    (raw_path / "ham").mkdir(parents=True)
    (raw_path / "spam").mkdir(parents=True)

    return DatasetBuilder(
        raw_path=str(raw_path),
        output_path=str(output_path)
    )


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "text": [
            f"legitimate message {i}"
            for i in range(100)
        ] + [
            f"spam message {i}"
            for i in range(100)
        ],
        "label": [0] * 100 + [1] * 100
    })


def write_email(builder, category, filename, body):
    path = builder.raw_path / category / filename

    path.write_text(
        f"Subject: Test email\n\n{body}",
        encoding="utf-8"
    )


def test_dataset_initialization(builder):
    assert builder.raw_path.exists()
    assert not builder.output_path.exists()


def test_load_emails(builder):
    write_email(builder, "ham", "001", "Team meeting")
    write_email(builder, "spam", "002", "Free cash")

    dataframe = builder.load_emails()

    assert len(dataframe) == 2
    assert set(dataframe.columns) == {"text", "label"}


def test_label_assignment(builder):
    write_email(builder, "ham", "001", "Team meeting")
    write_email(builder, "spam", "002", "Free cash")

    dataframe = builder.load_emails()

    assert dataframe.loc[
        dataframe["text"].str.contains("team meeting"),
        "label"
    ].iloc[0] == 0

    assert dataframe.loc[
        dataframe["text"].str.contains("free cash"),
        "label"
    ].iloc[0] == 1


def test_duplicate_removal(builder):
    write_email(builder, "ham", "001", "Team meeting")
    write_email(builder, "ham", "002", "Team meeting")

    dataframe = builder.load_emails()

    assert len(dataframe) == 1


def test_conflicting_labels_removed(builder):
    write_email(builder, "ham", "001", "Same message")
    write_email(builder, "spam", "002", "Same message")
    write_email(builder, "ham", "003", "Unique message")

    dataframe = builder.load_emails()

    assert len(dataframe) == 1
    assert "unique message" in dataframe.iloc[0]["text"]


def test_empty_email_removed(builder):
    path = builder.raw_path / "ham" / "001"
    path.write_bytes(b"")

    write_email(builder, "ham", "002", "Valid message")

    dataframe = builder.load_emails()

    assert len(dataframe) == 1


def test_non_email_files_ignored(builder):
    write_email(builder, "ham", "README", "Ignore me")
    write_email(builder, "ham", "001", "Valid message")

    dataframe = builder.load_emails()

    assert len(dataframe) == 1


def test_empty_dataset_rejected(builder):
    with pytest.raises(
        ValueError,
        match="No emails were loaded"
    ):
        builder.load_emails()


def test_split_sizes(builder, sample_dataframe):
    train, validation, test = builder.split_dataset(
        sample_dataframe
    )

    assert len(train) == 160
    assert len(validation) == 20
    assert len(test) == 20


def test_stratified_splitting(builder, sample_dataframe):
    train, validation, test = builder.split_dataset(
        sample_dataframe
    )

    assert train["label"].value_counts().to_dict() == {
        0: 80,
        1: 80
    }

    assert validation["label"].value_counts().to_dict() == {
        0: 10,
        1: 10
    }

    assert test["label"].value_counts().to_dict() == {
        0: 10,
        1: 10
    }


def test_no_dataset_overlap(builder, sample_dataframe):
    train, validation, test = builder.split_dataset(
        sample_dataframe
    )

    train_text = set(train["text"])
    validation_text = set(validation["text"])
    test_text = set(test["text"])

    assert train_text.isdisjoint(validation_text)
    assert train_text.isdisjoint(test_text)
    assert validation_text.isdisjoint(test_text)


def test_all_samples_preserved(builder, sample_dataframe):
    train, validation, test = builder.split_dataset(
        sample_dataframe
    )

    combined = pd.concat([train, validation, test])

    assert len(combined) == len(sample_dataframe)

    assert set(combined["text"]) == set(
        sample_dataframe["text"]
    )


def test_reproducible_splitting(builder, sample_dataframe):
    first = builder.split_dataset(sample_dataframe)
    second = builder.split_dataset(sample_dataframe)

    for first_split, second_split in zip(first, second):
        pd.testing.assert_frame_equal(
            first_split,
            second_split
        )


def test_build_creates_csv_files(builder):
    for i in range(10):
        write_email(
            builder, "ham", f"{i:03}",
            f"Legitimate message {i}"
        )

        write_email(
            builder, "spam", f"{i:03}",
            f"Spam message {i}"
        )

    result = builder.build()

    assert result == {
        "total": 20,
        "ham": 10,
        "spam": 10,
        "train": 16,
        "validation": 2,
        "test": 2
    }

    for filename, expected_size in [
        ("train.csv", 16),
        ("validation.csv", 2),
        ("test.csv", 2)
    ]:
        path = builder.output_path / filename

        assert path.exists()

        dataframe = pd.read_csv(path)

        assert len(dataframe) == expected_size
        assert list(dataframe.columns) == ["text", "label"]
