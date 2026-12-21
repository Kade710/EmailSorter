# EmailSorter

AI-powered email classification and security detection system developed by ZeroPower-X Consulting LLC.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![TypeScript](https://img.shields.io/badge/TypeScript-7.1-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-ML-orange)
![CUDA](https://img.shields.io/badge/NVIDIA-CUDA-76B900)
![Tests](https://img.shields.io/badge/tests-118%20passed-brightgreen)

## Overview

EmailSorter combines machine learning and rule-based security analysis to classify emails, identify potential spam, and detect suspicious phishing indicators.

The application uses a custom PyTorch neural network with NVIDIA CUDA acceleration when available. Python handles email ingestion, preprocessing, classification, and security analysis, while TypeScript manages structured event logging and reporting.

EmailSorter operates in read-only mode. Emails are classified without being automatically moved, modified, or deleted.

## Features

- Secure IMAP email retrieval
- SSL/TLS encrypted connections
- Gmail integration
- Email parsing and preprocessing
- Custom neural network classification
- CPU and NVIDIA CUDA support
- Spam detection
- Phishing indicator detection
- Suspicious URL analysis
- Risk-based email categorization
- Privacy-conscious JSONL event logging
- TypeScript reporting dashboard
- Automated regression and integration testing

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| PyTorch | Neural network training and inference |
| Pandas | Dataset processing |
| NVIDIA CUDA | GPU acceleration |
| TypeScript | Event logging and reporting |
| Node.js | TypeScript runtime |
| Pytest | Automated testing |
| IMAP | Email retrieval |
| SSL/TLS | Encrypted communication |
| JSONL | Structured event storage |

## Architecture

```mermaid
flowchart TD
    A[Email Server] --> B[IMAP Ingestion]
    B --> C[Email Parser]
    C --> D[Preprocessing]
    C --> F[Security Scanner]
    D --> E[PyTorch Classifier]
    E --> G[Sorting Engine]
    F --> G
    G --> H[Inbox]
    G --> I[Review]
    G --> J[Spam]
    G --> K[Suspected Phishing]
    I --> L[TypeScript Logger]
    J --> L
    K --> L
    L --> M[JSONL Event Storage]
    M --> N[Reporting Dashboard]
```

## Model Performance

The neural network was trained and evaluated using the Apache SpamAssassin Public Corpus.

### Dataset

| Metric | Value |
|---|---:|
| Total processed emails | 3,196 |
| Legitimate emails | 2,719 |
| Spam emails | 477 |
| Training samples | 2,556 |
| Validation samples | 320 |
| Test samples | 320 |
| Vocabulary size | 5,000 |
| Model parameters | 640,386 |

### Evaluation Results

| Metric | Result |
|---|---:|
| Validation accuracy | 98.44% |
| Held-out test accuracy | 97.81% |
| Precision | 88.68% |
| Recall | 97.92% |
| F1 score | 93.07% |
| False positive rate | 2.21% |

These results apply to the evaluated dataset and do not guarantee equivalent performance on modern email traffic.

## Email Categories

| Category | Description |
|---|---|
| Inbox | No significant risk detected |
| Review | Uncertain classification or moderate security risk |
| Spam | High model spam score |
| Suspected Phishing | High heuristic security risk |

Categories represent classification decisions. They do not correspond to automatic mailbox modifications.

## Installation

Clone the repository:

```bash
git clone https://github.com/Kade710/EmailSorter.git
cd EmailSorter
```

Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
npm ci
```

The training dataset and model checkpoints are not distributed with the repository. Follow the installation documentation to prepare the dataset and train the model before running the application.

See [Installation Guide](docs/installation.md).

## Usage

After preparing the trained model, start EmailSorter:

```bash
python main.py --limit 10
```

The application prompts for email credentials securely through the terminal.

For Gmail configuration, see [Gmail Setup](docs/gmail-setup.md).

### Reporting Dashboard

```bash
npm run report
```

The reporting dashboard summarizes recorded security events, email categories, risk levels, model scores, and detected security indicators.

## Testing

EmailSorter has 118 passing automated tests across eight testing areas.

| Test Suite | Passed |
|---|---:|
| Email ingestion | 7 |
| IMAP connection | 15 |
| Preprocessing | 13 |
| Dataset construction | 14 |
| AI classification | 16 |
| Security detection | 24 |
| Email sorting | 20 |
| Python-TypeScript integration | 9 |
| **Total** | **118** |

Run the regression suite:

```bash
python -m pytest tests/ -v
```

Verify TypeScript:

```bash
npm run check
npm run build
```

Recorded verification results are available in [docs/testing](docs/testing/).

## Security and Privacy

EmailSorter is designed to minimize unnecessary exposure of email content.

- Read-only mailbox access
- TLS-encrypted email retrieval
- Password input without terminal echo
- No automatic email deletion
- No automatic mailbox modifications
- Local model inference
- No automatic navigation to suspicious URLs
- Structured logging that excludes raw email content and identifying email metadata
- Local datasets, model checkpoints, and security logs excluded from current Git tracking

Security classifications are heuristic assessments and should not be treated as definitive proof of malicious activity.

## Documentation

- [System Architecture](docs/architecture.md)
- [Installation Guide](docs/installation.md)
- [Gmail Configuration](docs/gmail-setup.md)
- [Model Performance](docs/model-performance.md)
- [Security Design](docs/security.md)
- [Known Limitations](docs/limitations.md)
- [Testing Results](docs/testing/)
- [Changelog](CHANGELOG.md)

## Dataset Attribution

Apache SpamAssassin Public Corpus:

https://spamassassin.apache.org/old/publiccorpus/

## Project Status

Version 1.0.0 — Initial Candidate

The core application has completed functional testing, model evaluation, live Gmail integration testing, and automated regression testing.

## Developer

**Jonathon Kade Anderson**

ZeroPower-X Consulting LLC

GitHub: https://github.com/Kade710

## License

See [LICENSE](LICENSE) for licensing information.
