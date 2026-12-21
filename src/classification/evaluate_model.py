import pandas as pd

from .classifier import EmailClassifier


def main():
    dataset = pd.read_csv(
        "datasets/processed/test.csv",
        keep_default_na=False
    )

    classifier = EmailClassifier(
        "models/email_classifier.pt"
    )

    texts = dataset["text"].tolist()
    labels = dataset["label"].tolist()

    results = classifier.classify_batch(texts)

    tp = 0
    tn = 0
    fp = 0
    fn = 0

    for actual, result in zip(labels, results):
        predicted = result["class_id"]

        if actual == 1 and predicted == 1:
            tp += 1

        elif actual == 0 and predicted == 0:
            tn += 1

        elif actual == 0 and predicted == 1:
            fp += 1

        elif actual == 1 and predicted == 0:
            fn += 1

    total = tp + tn + fp + fn

    accuracy = (tp + tn) / total

    precision = tp / (tp + fp) if tp + fp else 0

    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    false_positive_rate = (
        fp / (fp + tn) if fp + tn else 0
    )

    print("\nEmailSorter Model Evaluation")
    print("=" * 40)

    print(f"Device: {classifier.device}")
    print(f"Testing samples: {total}")

    print("\nConfusion Matrix:")
    print(f"True Positives:  {tp}")
    print(f"True Negatives:  {tn}")
    print(f"False Positives: {fp}")
    print(f"False Negatives: {fn}")

    print("\nPerformance Metrics:")
    print(f"Accuracy:            {accuracy:.2%}")
    print(f"Precision:           {precision:.2%}")
    print(f"Recall:              {recall:.2%}")
    print(f"F1 Score:            {f1:.2%}")
    print(f"False Positive Rate: {false_positive_rate:.2%}")


if __name__ == "__main__":
    main()
