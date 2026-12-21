
# Model Performance

## Overview

EmailSorter uses a custom feedforward neural network developed with PyTorch to classify email messages as legitimate (ham) or spam.

The model supports CPU execution and NVIDIA CUDA acceleration. Training and evaluation were performed locally using an NVIDIA GeForce RTX 2070 SUPER.

## Dataset

Source: Apache SpamAssassin Public Corpus

https://spamassassin.apache.org/old/publiccorpus/

### Dataset Composition

| Category | Original Samples | Processed Samples |
|---|---:|---:|
| Ham | 2,750 | 2,719 |
| Spam | 500 | 477 |
| Total | 3,250 | 3,196 |

A total of 54 samples were removed during dataset preprocessing.

### Dataset Distribution

| Partition | Ham | Spam | Total |
|---|---:|---:|---:|
| Training | 2,175 | 381 | 2,556 |
| Validation | 272 | 48 | 320 |
| Testing | 272 | 48 | 320 |
| Total | 2,719 | 477 | 3,196 |

The dataset was divided using an approximately 80/10/10 stratified split.

A fixed random seed of 42 was used for dataset construction and model training.

The tokenizer vocabulary was fitted exclusively on training data to reduce data leakage.

## Model Configuration

| Parameter | Value |
|---|---|
| Framework | PyTorch |
| Architecture | Feedforward neural network |
| Input representation | Bag-of-words |
| Input features | 5,000 |
| Hidden units | 128 |
| Output classes | 2 |
| Activation | ReLU |
| Dropout | 0.2 |
| Optimizer | Adam |
| Learning rate | 0.001 |
| Loss function | Weighted CrossEntropyLoss |
| Batch size | 32 |
| Training epochs | 20 |
| Trainable parameters | 640,386 |

### Class Labels

| Class ID | Label |
|---|---|
| 0 | Ham |
| 1 | Spam |

### Class Imbalance

The dataset contains substantially more legitimate emails than spam emails.

Weighted cross-entropy was implemented to reduce the influence of class imbalance during training.

| Class | Training Weight |
|---|---:|
| Ham | 0.587586 |
| Spam | 3.354331 |

## Training Environment

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04 LTS |
| Processor | Intel Core i7-4790K |
| System memory | 32 GB DDR3 |
| GPU | NVIDIA GeForce RTX 2070 SUPER |
| GPU memory | 8 GB |
| Python | 3.12.3 |
| PyTorch | 2.16.0+cu132 |
| CUDA | 13.2 |
| Training device | CUDA |

## Training Results

| Epoch | Training Loss |
|---:|---:|
| 1 | 0.3531 |
| 2 | 0.0725 |
| 3 | 0.0479 |
| 4 | 0.0185 |
| 5 | 0.0114 |
| 6 | 0.0069 |
| 7 | 0.0044 |
| 8 | 0.0035 |
| 9 | 0.0028 |
| 10 | 0.0279 |
| 11 | 0.0054 |
| 12 | 0.0017 |
| 13 | 0.0056 |
| 14 | 0.0017 |
| 15 | 0.0014 |
| 16 | 0.0013 |
| 17 | 0.0011 |
| 18 | 0.0010 |
| 19 | 0.0009 |
| 20 | 0.0008 |

Training loss decreased substantially over 20 epochs, with temporary increases during epochs 10 and 13.

The final training loss was 0.0008.

Low training loss indicates that the model learned the training samples effectively. It does not independently establish generalization performance.

## Validation Results

| Metric | Result |
|---|---:|
| Validation samples | 320 |
| Correct predictions | 315 |
| Incorrect predictions | 5 |
| Validation accuracy | 98.44% |
| Validation loss | 0.5960 |

The difference between training and validation loss indicates potential overfitting and model overconfidence.

## Held-Out Test Results

The trained model was evaluated using a separate test partition that was not used for training or vocabulary construction.

| Metric | Result |
|---|---:|
| Test samples | 320 |
| Correct predictions | 313 |
| Incorrect predictions | 7 |
| Accuracy | 97.81% |
| Precision | 88.68% |
| Recall | 97.92% |
| F1 score | 93.07% |
| False positive rate | 2.21% |
| False negative rate | 2.08% |
| Specificity | 97.79% |

## Confusion Matrix

| Actual / Predicted | Ham | Spam |
|---|---:|---:|
| Ham | 266 | 6 |
| Spam | 1 | 47 |

| Classification Outcome | Count |
|---|---:|
| True positives | 47 |
| True negatives | 266 |
| False positives | 6 |
| False negatives | 1 |

The model correctly identified 47 of 48 spam messages.

Six legitimate messages were incorrectly classified as spam.

One spam message was incorrectly classified as legitimate.

## Evaluation Metrics

### Accuracy

Accuracy measures the proportion of all correctly classified messages.

Accuracy = (TP + TN) / (TP + TN + FP + FN)

Result: 97.81%

### Precision

Precision measures the proportion of predicted spam messages that were actually spam.

Precision = TP / (TP + FP)

Result: 88.68%

### Recall

Recall measures the proportion of actual spam messages correctly identified.

Recall = TP / (TP + FN)

Result: 97.92%

### F1 Score

The F1 score combines precision and recall using their harmonic mean.

F1 = 2 × (Precision × Recall) / (Precision + Recall)

Result: 93.07%

### False Positive Rate

The false positive rate measures the proportion of legitimate messages incorrectly classified as spam.

FPR = FP / (FP + TN)

Result: 2.21%

## Baseline Comparison

A majority-class baseline predicts every email as legitimate.

| Metric | Majority Baseline | EmailSorter |
|---|---:|---:|
| Accuracy | 85.00% | 97.81% |
| Spam recall | 0.00% | 97.92% |
| Correct predictions | 272 | 313 |
| Incorrect predictions | 48 | 7 |

The trained model improved accuracy by 12.81 percentage points compared with the majority-class baseline.

Classification errors decreased by approximately 85.42%.

## Operational Classification

The sorting engine uses additional decision thresholds to reduce the risk of incorrectly categorizing legitimate messages.

| Model Spam Score | Default Decision |
|---|---|
| Below 0.50 | Inbox |
| 0.50 to below 0.95 | Review |
| 0.95 or higher | Spam |

Independent security analysis can override these decisions.

High security risk produces a suspected phishing classification.

Medium security risk produces a review classification.

These operational decisions are separate from the binary model evaluation results.

## Live Integration Testing

EmailSorter was tested against a live Gmail inbox using secure, read-only IMAP access.

A five-message integration run produced the following results after a security scoring correction:

| Category | Count |
|---|---:|
| Processed messages | 5 |
| Inbox | 2 |
| Review | 3 |
| Spam | 0 |
| Suspected phishing | 0 |
| Logged events | 3 |
| Logging errors | 0 |
| Modified messages | 0 |
| Deleted messages | 0 |

This test verified application integration and operational functionality.

It was not a statistically representative evaluation of classification accuracy.

## Regression Testing

| Testing Area | Passed |
|---|---:|
| Email ingestion | 7 |
| IMAP communication | 15 |
| Preprocessing | 13 |
| Dataset construction | 14 |
| Classification | 16 |
| Security detection | 24 |
| Sorting | 20 |
| Python-TypeScript integration | 9 |
| Total | 118 |

Final recorded regression execution:

118 passed in 7.51 seconds

## Reproducing Results

Train the model:

```bash
python -m src.classification.train_model
```

Evaluate the trained model:

```bash
python -m src.classification.evaluate_model
```

Execute automated regression tests:

```bash
python -m pytest tests/ -v
```

Results may vary across hardware configurations, dependency versions, and numerical execution environments.

## Performance Limitations

- The training dataset contains historical email samples.
- Modern spam and phishing techniques may not be represented.
- Bag-of-words encoding does not preserve contextual word order.
- Model output scores are not calibrated probabilities.
- Training and validation loss indicate potential overfitting.
- Legitimate messages can receive high spam scores.
- Exact duplicate removal does not eliminate all possible near-duplicate samples.
- Security heuristics have not been evaluated against a dedicated labeled phishing dataset.
- CPU and GPU performance benchmarks have not been formally conducted.
- Production-scale performance has not been established.

The reported metrics describe the evaluated dataset and should not be interpreted as guaranteed performance across all email environments.

## Conclusion

EmailSorter demonstrates the implementation of a complete machine learning classification pipeline, including:

- Dataset construction
- Data preprocessing
- Feature extraction
- Class imbalance handling
- Neural network development
- GPU-accelerated training
- Validation and held-out evaluation
- Model checkpoint management
- Application integration
- Automated regression testing

The initial model achieved 97.81% held-out test accuracy and a 93.07% F1 score.

Application version: 1.0.0

Developer: ZeroPower-X Consulting LLC

