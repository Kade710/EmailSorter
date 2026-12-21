import pandas as pd
import torch

from .tokenizer import EmailTokenizer
from .trainer import EmailTrainer


def main():
    torch.manual_seed(42)

    train = pd.read_csv(
        "datasets/processed/train.csv",
        keep_default_na=False
    )

    validation = pd.read_csv(
        "datasets/processed/validation.csv",
        keep_default_na=False
    )

    train_texts = train["text"].tolist()
    train_labels = train["label"].tolist()

    validation_texts = validation["text"].tolist()
    validation_labels = validation["label"].tolist()

    tokenizer = EmailTokenizer(
        max_vocab_size=5000
    )

    tokenizer.fit(train_texts)

    counts = torch.bincount(
        torch.tensor(train_labels, dtype=torch.long),
        minlength=2
    ).float()

    class_weights = counts.sum() / (2 * counts)

    trainer = EmailTrainer(
        tokenizer=tokenizer,
        learning_rate=0.001,
        class_weights=class_weights
    )

    print("Device:", trainer.device)
    print("Vocabulary size:", tokenizer.vocab_size)
    print("Training samples:", len(train_texts))
    print("Validation samples:", len(validation_texts))
    print("Class weights:", class_weights.tolist())

    print("\nStarting model training...\n")

    trainer.train(
        train_texts,
        train_labels,
        epochs=20,
        batch_size=32
    )

    results = trainer.evaluate(
        validation_texts,
        validation_labels
    )

    print("\nValidation results:")

    print(f"Loss: {results['loss']:.4f}")
    print(f"Accuracy: {results['accuracy']:.2%}")
    print(f"Correct: {results['correct']}")
    print(f"Total: {results['total']}")

    trainer.save("models/email_classifier.pt")


if __name__ == "__main__":
    main()
