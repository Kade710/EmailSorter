
# Known Limitations

## Overview

EmailSorter v1.0.0 is a functional AI-powered email classification and security analysis application.

Although the application has completed automated regression testing, model evaluation, and live Gmail integration testing, several limitations remain.

This document identifies known technical limitations and potential areas for future development.

## Machine Learning

| Limitation | Impact |
|---|---|
| Historical training dataset | Modern spam techniques may not be represented |
| Bag-of-words encoding | Does not preserve word order or contextual meaning |
| Fixed vocabulary | Previously unseen words may be ignored |
| Binary classification | The neural network only distinguishes ham from spam |
| Class imbalance | May influence classification behavior |
| Uncalibrated model scores | Scores do not represent verified probabilities |
| Potential overfitting | May reduce performance on unfamiliar messages |

The model achieved 97.81% accuracy on its held-out test dataset.

This result does not guarantee equivalent accuracy when processing modern email traffic.

The difference between training and validation loss indicates potential overfitting and model overconfidence.

## Dataset Limitations

The Apache SpamAssassin Public Corpus contains historical email samples primarily collected during the early 2000s.

The dataset may not adequately represent:

- Modern phishing campaigns.
- AI-generated spam.
- Contemporary social engineering techniques.
- Modern email formatting.
- Multilingual email content.
- Current marketing and tracking technologies.
- Organization-specific communication patterns.

Exact duplicate text and conflicting labels are removed during preprocessing.

However, near-duplicate messages may remain within different dataset partitions.

## Security Detection

EmailSorter uses heuristic security indicators rather than verified threat intelligence.

| Limitation | Impact |
|---|---|
| Keyword-based detection | Legitimate messages may trigger warnings |
| Structural URL analysis | Cannot establish destination safety |
| Reply-To comparison | Legitimate domain differences may trigger warnings |
| Maximum URL risk scoring | Multiple suspicious links may not increase the combined URL score |
| No sender authentication verification | Cannot independently establish sender authenticity |
| No dedicated phishing evaluation dataset | Phishing detection accuracy remains unmeasured |

A high security risk classification indicates suspicious characteristics rather than confirmed malicious activity.

A low security risk classification does not guarantee that a message is safe.

## Email Integration

The current application supports secure IMAP connections using compatible username and password authentication.

Known limitations include:

- OAuth 2.0 is not implemented.
- Gmail authentication requires an eligible app password.
- Other email providers have not been comprehensively tested.
- Continuous background monitoring is not implemented.
- Email synchronization is not implemented.
- Previously processed messages may be scanned again.
- Attachment contents are not scanned for malware.

EmailSorter intentionally uses read-only mailbox access.

Automatic message movement, deletion, and quarantine are outside the scope of version 1.0.0.

## Logging and Storage

Security events are stored locally using JSON Lines format.

| Limitation | Impact |
|---|---|
| Local filesystem storage | No centralized event management |
| No database integration | Limited querying capabilities |
| No automatic log rotation | Log files may grow over time |
| No event deduplication | Repeated scans may create duplicate records |
| No encryption at rest | Protection depends on operating system security |
| No cryptographic event signing | Log integrity is not independently verified |

The reporting dashboard summarizes recorded events rather than all processed emails.

Dashboard statistics should not be interpreted as model accuracy measurements.

## Application Performance

EmailSorter is designed as a lightweight local application.

The following areas have not been formally benchmarked:

- CPU versus GPU execution speed.
- Maximum email processing throughput.
- Large mailbox processing.
- Long-duration execution.
- Peak memory consumption.
- Concurrent user workloads.
- Enterprise-scale deployment.

Python invokes a separate TypeScript subprocess for each flagged email.

This approach simplifies cross-language integration but introduces additional processing overhead.

## Deployment and Compatibility

The application was developed and tested primarily on Ubuntu 24.04 LTS.

Compatibility with the following environments has not been comprehensively verified:

- Microsoft Windows.
- macOS.
- Alternative Linux distributions.
- ARM-based processors.
- AMD GPU acceleration.
- Alternative Python and Node.js versions.

The development environment uses Node.js 18, which has reached end of life.

Migration to a supported Node.js LTS release is recommended for future development.

Python dependencies are currently unpinned, which may affect installation reproducibility.

A completely fresh installation using the published installation guide has not been independently verified.

## Testing Limitations

The application has completed 118 automated tests covering its primary components and integration workflows.

However, automated functional testing does not establish complete system correctness or security.

The following evaluations have not been completed:

- Independent security audit.
- Penetration testing.
- Formal code coverage measurement.
- Adversarial machine learning evaluation.
- Dedicated phishing detection benchmarking.
- Production-scale load testing.
- Comprehensive cross-platform testing.
- Independent installation verification.

Live Gmail testing verified application functionality but was not a statistically representative accuracy evaluation.

## Future Development Opportunities

Potential improvements include:

| Area | Proposed Improvement |
|---|---|
| Machine learning | Modern and expanded training datasets |
| Classification | Improved contextual text representation |
| Model reliability | Probability calibration |
| Model training | Early stopping and improved regularization |
| Authentication | OAuth 2.0 integration |
| Security | SPF, DKIM, and DMARC verification |
| Security | Optional attachment analysis |
| Logging | Event deduplication and log rotation |
| Storage | SQLite database integration |
| Performance | Batch processing and benchmarking |
| Deployment | Containerized application environment |
| Testing | Continuous integration and code coverage |
| Dependencies | Version pinning and supported Node.js migration |
| Interface | Improved reporting and visualization |

These improvements are potential development opportunities rather than committed release requirements.

## Intended Use

EmailSorter is intended for:

- Machine learning experimentation.
- Defensive cybersecurity research.
- Email classification assistance.
- Local security event analysis.
- Software engineering demonstrations.
- Educational and professional portfolio development.

EmailSorter is not intended to replace enterprise email security infrastructure or serve as the sole mechanism for determining whether an email is malicious.

Users should independently verify suspicious messages before taking action.

## Project Status

Application version: 1.0.0

Development status: Functional release candidate

Automated tests: 118 passed

Held-out model accuracy: 97.81%

Production readiness: Not independently established

Developer: ZeroPower-X Consulting LLC

