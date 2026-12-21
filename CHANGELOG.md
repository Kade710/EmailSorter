
# Changelog

All notable changes to EmailSorter will be documented in this file.

This project follows Semantic Versioning.

## [1.0.0] - Initial Release

### Added

#### Core Application
- Python-based command-line application.
- Modular application architecture.
- Secure IMAP email retrieval.
- Gmail app-password authentication.
- Email parsing and character encoding support.
- Read-only mailbox processing.
- Configurable email retrieval limits.

#### Machine Learning
- Custom PyTorch feedforward neural network.
- Automatic CPU and NVIDIA CUDA device selection.
- Bag-of-words tokenization.
- Vocabulary construction with 5,000 features.
- Weighted cross-entropy for class imbalance.
- Model training and validation workflows.
- Model checkpoint storage and loading.
- Held-out model evaluation.

#### Data Processing
- Apache SpamAssassin Public Corpus integration.
- Email text normalization.
- HTML entity decoding and tag removal.
- URL normalization.
- Exact duplicate removal.
- Conflicting label removal.
- Reproducible stratified dataset splitting.

#### Cybersecurity
- Passive suspicious URL analysis.
- Phishing indicator detection.
- Reply-To domain comparison.
- Heuristic security risk scoring.
- Security-based classification overrides.
- Four email classification categories:
  - Inbox
  - Review
  - Spam
  - Suspected phishing

#### Logging and Reporting
- TypeScript security event logger.
- Python-TypeScript subprocess integration.
- Structured JSON input validation.
- JSONL event storage.
- UUID-based event identification.
- Privacy-conscious event logging.
- Restricted local log permissions.
- Command-line reporting dashboard.

#### Testing
- Email ingestion tests.
- Mocked IMAP communication tests.
- Data preprocessing tests.
- Dataset construction tests.
- Neural network training and inference tests.
- CUDA execution verification.
- Security detection tests.
- Email sorting tests.
- Python-TypeScript integration tests.
- Live Gmail integration testing.

#### Documentation
- Project README.
- System architecture documentation.
- Installation guide.
- Gmail authentication guide.
- Model performance documentation.
- Security design documentation.
- Known limitations.
- Regression testing records.
- Project changelog.

### Fixed

- Resolved Gmail authentication configuration issues.
- Improved handling of unsupported email character encodings.
- Corrected TypeScript Node.js type configuration.
- Corrected excessive security risk accumulation across multiple URLs.
- Added regression coverage for URL risk score inflation.
- Resolved Python interpreter configuration issues in Visual Studio Code.
- Excluded generated datasets, model checkpoints, and local security logs from current Git tracking.

### Model Performance

| Metric | Result |
|---|---:|
| Processed dataset | 3,196 emails |
| Trainable parameters | 640,386 |
| Training epochs | 20 |
| Final training loss | 0.0008 |
| Validation accuracy | 98.44% |
| Held-out test accuracy | 97.81% |
| Precision | 88.68% |
| Recall | 97.92% |
| F1 score | 93.07% |
| False positive rate | 2.21% |

### Verification

| Verification | Result |
|---|---|
| Python automated tests | 118 passed |
| TypeScript type checking | Passed |
| TypeScript compilation | Passed |
| Python dependency integrity | Passed |
| CUDA execution | Passed |
| Live Gmail integration | Passed |
| Security event logging | Passed |
| Reporting dashboard | Passed |

### Security and Privacy

- Email credentials are entered interactively.
- Email retrieval uses SSL/TLS encryption.
- Mailboxes are accessed in read-only mode.
- Suspicious URLs are analyzed without visiting their destinations.
- Raw email content is excluded from persistent security event logs.
- Model inference is performed locally.
- No automatic email movement or deletion is performed.

### Known Limitations

- Historical training dataset.
- Potential model overfitting.
- Uncalibrated model output scores.
- Heuristic security detection.
- No OAuth 2.0 authentication.
- No attachment malware scanning.
- No database integration.
- No automatic mailbox modification.
- No independent security audit.
- No production-scale performance benchmarking.

See docs/limitations.md for additional information.

---

Developed by Jonathon Kade Anderson

ZeroPower-X Consulting LLC

