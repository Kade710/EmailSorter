
# System Architecture

## Overview

EmailSorter is a modular email classification and security analysis system that combines machine learning with heuristic threat detection.

The architecture separates application responsibilities into independent components to improve maintainability, testability, and extensibility.

Python manages the core processing pipeline, while TypeScript handles structured event logging and reporting.

## Design Objectives

- Maintain a modular application architecture.
- Support CPU and GPU execution.
- Separate machine learning from security analysis.
- Protect user privacy.
- Prevent unintended mailbox modifications.
- Minimize external dependencies.
- Support reproducible testing and model training.

## System Architecture

```mermaid
flowchart TD
    A[Email Server] -->|IMAP over TLS| B[Email Reader]
    B --> C[Email Parser]

    C --> D[Email Cleaner]
    D --> E[Tokenizer]
    E --> F[PyTorch Neural Network]

    C --> G[Link Analyzer]
    C --> H[Phishing Detector]

    G --> I[Security Scanner]
    H --> I

    F --> J[Email Sorting Engine]
    I --> J

    J --> K[Inbox]
    J --> L[Review]
    J --> M[Spam]
    J --> N[Suspected Phishing]

    L --> O[TypeScript Logger]
    M --> O
    N --> O

    O --> P[JSONL Event Storage]
    P --> Q[Reporting Dashboard]
```

## Component Architecture

### Application Entry Point

Location: `main.py`

Responsibilities:

- Process command-line arguments.
- Request email credentials.
- Initialize application components.
- Establish an IMAP connection.
- Retrieve and process emails.
- Forward flagged events to the TypeScript logger.
- Display processing statistics.

### Ingestion Layer

Location: `src/ingestion/`

| Component | Responsibility |
|---|---|
| email_reader.py | Secure IMAP communication |
| email_parser.py | Email parsing and body decoding |

The ingestion layer retrieves emails using encrypted IMAP connections.

Mailboxes are selected in read-only mode, and messages are retrieved using BODY.PEEK[] to avoid marking unread messages as read.

### Preprocessing Layer

Location: `src/preprocessing/`

| Component | Responsibility |
|---|---|
| email_cleaner.py | Text normalization |
| data_processor.py | Structured data processing |
| dataset_builder.py | Dataset construction and splitting |

Preprocessing operations include:

- Lowercase conversion
- HTML entity decoding
- HTML tag removal
- URL normalization
- Whitespace normalization
- Word and character counting
- Duplicate removal
- Conflicting label removal
- Stratified dataset splitting

### Classification Layer

Location: `src/classification/`

| Component | Responsibility |
|---|---|
| tokenizer.py | Vocabulary construction and tensor encoding |
| model.py | Neural network architecture |
| trainer.py | Model training and checkpoint storage |
| classifier.py | Model loading and inference |
| train_model.py | Training workflow |
| evaluate_model.py | Held-out model evaluation |

## Neural Network Architecture

```mermaid
flowchart TD
    A[Normalized Email Text]
    A --> B[Bag-of-Words Encoding]
    B --> C[Input Layer: 5000 Features]
    C --> D[Linear Layer: 128 Units]
    D --> E[ReLU Activation]
    E --> F[Dropout: 20 Percent]
    F --> G[Output Layer: 2 Classes]
    G --> H[Softmax During Inference]
    H --> I[Ham Score]
    H --> J[Spam Score]
```

| Parameter | Configuration |
|---|---|
| Framework | PyTorch |
| Model type | Feedforward neural network |
| Input representation | Bag-of-words |
| Vocabulary size | 5,000 |
| Hidden units | 128 |
| Output classes | 2 |
| Activation | ReLU |
| Dropout | 0.2 |
| Optimizer | Adam |
| Learning rate | 0.001 |
| Loss function | Weighted CrossEntropyLoss |
| Trainable parameters | 640,386 |
| Training epochs | 20 |
| Batch size | 32 |

The application automatically selects CUDA when a compatible GPU and PyTorch installation are available. Otherwise, it uses the CPU.

## Security Layer

Location: `src/security/`

| Component | Responsibility |
|---|---|
| link_analyzer.py | URL extraction and suspicious URL analysis |
| phishing_detector.py | Text and email header analysis |
| security_scanner.py | Combined security risk assessment |

The security layer operates independently of the neural network.

It evaluates indicators including:

- Unencrypted HTTP URLs
- IP-based URLs
- URL shortening services
- Embedded URL credentials
- Punycode domains
- Suspicious domain keywords
- Excessively long URLs
- Urgent language
- Credential requests
- Financial requests
- Threatening language
- Unsolicited rewards
- Reply-To domain mismatches

URLs are analyzed locally without automatically visiting their destinations.

## Sorting Layer

Location: `src/sorting/`

The sorting engine combines model scores with security risk assessments.

### Decision Priority

| Priority | Condition | Category |
|---|---|---|
| 1 | High security risk | Suspected phishing |
| 2 | Medium security risk | Review |
| 3 | Spam score >= 0.95 | Spam |
| 4 | Spam score >= 0.50 | Review |
| 5 | Remaining messages | Inbox |

Security risk takes priority over machine learning classification.

These categories are application-level decisions and do not automatically modify the mailbox.

## TypeScript Layer

Location: `typescript/`

| Component | Responsibility |
|---|---|
| interfaces.ts | Structured data interfaces |
| logger.ts | Event validation and persistent logging |
| dashboard.ts | Statistical reporting |

### Python-TypeScript Communication

```mermaid
sequenceDiagram
    participant Python
    participant Logger as TypeScript Logger
    participant Storage as JSONL Storage
    participant Dashboard

    Python->>Logger: JSON classification result via stdin
    Logger->>Logger: Validate event data
    Logger->>Storage: Append sanitized event
    Logger-->>Python: JSON execution result
    Dashboard->>Storage: Read recorded events
    Storage-->>Dashboard: Event records
    Dashboard->>Dashboard: Calculate statistics
```

Python invokes the TypeScript logger through a subprocess.

JSON is used as the communication format between the two languages.

The logger validates incoming event data before storing selected fields and returns a structured execution result to Python.

## Data Storage

| Directory | Purpose |
|---|---|
| datasets/raw/ | Original training emails |
| datasets/processed/ | Processed dataset partitions |
| models/ | Trained model checkpoints |
| logs/ | Local security event records |
| database/ | Reserved for future database integration |
| docs/ | Technical documentation |
| tests/ | Automated testing |
| dist/ | Compiled TypeScript output |

Generated datasets, trained checkpoints, and security logs are excluded from current Git tracking.

The current version uses JSONL event storage and does not require a database server.

## Dataset Architecture

```mermaid
flowchart TD
    A[SpamAssassin Public Corpus]
    A --> B[Raw Email Parsing]
    B --> C[Text Normalization]
    C --> D[Duplicate and Conflict Removal]
    D --> E[3196 Processed Emails]
    E --> F[Training: 2556]
    E --> G[Validation: 320]
    E --> H[Testing: 320]
    F --> I[Model Training]
    G --> J[Validation]
    H --> K[Held-Out Evaluation]
```

Dataset splitting uses stratified sampling with a fixed random seed of 42.

The tokenizer vocabulary is constructed using training data only.

Exact duplicate text and conflicting labels are removed before dataset splitting.

## Testing Architecture

The application has 118 passing automated tests.

Testing covers:

- Email parsing
- Mocked IMAP communication
- Data preprocessing
- Dataset construction
- Neural network training and inference
- CUDA execution
- Security analysis
- Sorting decisions
- Python-TypeScript integration

Temporary directories and synthetic email samples are used during automated testing to avoid modifying production model checkpoints, training datasets, or existing event logs.

Live Gmail integration was verified separately.

## Architectural Limitations

- Bag-of-words encoding does not preserve word order.
- The training corpus contains historical email samples.
- Security detection relies on heuristic indicators.
- Model scores are not calibrated probabilities.
- Repeated scans can produce duplicate event records.
- TypeScript logging uses a separate subprocess for each flagged email.
- No distributed processing infrastructure is implemented.
- No database server is required or currently integrated.
- Automatic mailbox modification is intentionally disabled.

## Architecture Status

Version: 1.0.0

Architecture: Modular local application

Deployment: Command-line interface

Processing: CPU or NVIDIA CUDA

Storage: Local filesystem and JSONL

Developer: ZeroPower-X Consulting LLC

