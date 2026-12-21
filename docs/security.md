
# Security Design

## Overview

EmailSorter combines machine learning classification with independent, rule-based security analysis to identify potentially suspicious email messages.

The security architecture prioritizes confidentiality, safe email processing, local execution, and prevention of unintended mailbox modifications.

EmailSorter is a defensive security application designed to assist users with identifying potential email threats.

## Security Objectives

- Protect email authentication credentials.
- Encrypt communication with email servers.
- Prevent unintended mailbox modifications.
- Identify suspicious URLs and phishing indicators.
- Minimize persistent storage of sensitive information.
- Validate cross-language application data.
- Maintain local control over security processing.
- Prevent automatic interaction with suspicious content.

## Secure Email Communication

EmailSorter retrieves messages using IMAP over SSL/TLS.

| Configuration | Value |
|---|---|
| Protocol | IMAP |
| Default port | 993 |
| Encryption | SSL/TLS |
| Certificate validation | Enabled |
| Connection timeout | 30 seconds |
| Mailbox access | Read-only |
| Message retrieval | BODY.PEEK[] |

Python's SSL default context provides certificate and hostname verification.

Read-only mailbox selection and BODY.PEEK[] retrieval are used to avoid modifying messages or changing their read status.

## Authentication Security

Email credentials are supplied interactively through the command-line interface.

Password input is handled using Python's getpass module to prevent credentials from appearing in terminal output.

Security practices include:

- No hardcoded authentication credentials.
- No persistent password storage.
- No credential transmission to external AI services.
- No intentional credential logging.
- Support for Gmail app-password authentication.
- TLS-encrypted authentication.

OAuth 2.0 authentication is not implemented in version 1.0.0.

Users should revoke application passwords when they are no longer required.

## Security Analysis Architecture

```mermaid
flowchart TD
    A[Retrieved Email] --> B[Link Analyzer]
    A --> C[Phishing Detector]

    B --> D[URL Risk Assessment]
    C --> E[Phishing Risk Assessment]

    D --> F[Security Scanner]
    E --> F

    F --> G[Combined Risk Score]
    G --> H[Risk Classification]
    H --> I[Email Sorting Engine]

    J[PyTorch Classifier] --> I
    I --> K[TypeScript Logger]
    K --> L[Local JSONL Storage]
```

Security analysis operates independently of the machine learning model.

This allows suspicious messages to receive additional scrutiny even when the neural network assigns a low spam score.

## Threat Detection

### Suspicious URL Analysis

Location: `src/security/link_analyzer.py`

The link analyzer extracts HTTP and HTTPS URLs from email content and evaluates structural security indicators.

| Indicator | Description |
|---|---|
| Unencrypted HTTP | URL does not use HTTPS |
| IP-based URL | Destination uses an IP address |
| URL shortener | Destination uses a recognized shortening service |
| Embedded credentials | URL contains authentication information |
| Punycode domain | Domain contains encoded internationalized characters |
| Suspicious keywords | Hostname contains security-sensitive terminology |
| Excessive URL length | URL exceeds 200 characters |
| Missing hostname | URL does not contain a valid hostname |
| Malformed URL | URL cannot be parsed correctly |

Indicators contribute to a heuristic risk score.

Individual indicators do not establish that a URL is malicious.

Legitimate services may use long URLs, internationalized domains, shortened links, or security-related terminology.

### Passive URL Analysis

EmailSorter does not automatically:

- Visit extracted URLs.
- Follow redirects.
- Download remote content.
- Execute embedded scripts.
- Submit information to external websites.
- Query external threat intelligence services.

URL analysis is performed locally using structural inspection.

## Phishing Detection

Location: `src/security/phishing_detector.py`

The phishing detector evaluates email content and selected header information.

| Indicator | Risk Weight |
|---|---:|
| Urgent language | 1 |
| Credential request | 3 |
| Financial request | 2 |
| Threatening language | 2 |
| Unsolicited reward | 2 |
| Reply-To domain mismatch | 2 |

Examples of suspicious language include:

- Verify your account
- Enter your password
- Act now
- Account suspended
- Wire transfer
- Claim your prize

These patterns are evaluated as potential security indicators rather than definitive evidence of malicious intent.

### Header Analysis

The detector compares the sender domain with the Reply-To domain when the relevant headers are available.

A domain mismatch contributes to the security risk score.

Legitimate mailing services, customer support platforms, and marketing systems may also use different sender and Reply-To domains.

Header comparison does not independently authenticate the sender.

## Security Risk Scoring

Location: `src/security/security_scanner.py`

The security scanner combines URL analysis and phishing detection results.

Combined risk score:

Total Risk = Maximum Suspicious URL Score + Phishing Risk Score

### Risk Classification

| Risk Score | Risk Level |
|---|---|
| 0 | None |
| 1 | Low |
| 2–4 | Medium |
| 5 or higher | High |

### Risk Score Inflation Correction

During live integration testing, the original implementation accumulated risk scores across all suspicious URLs within an email.

This caused messages containing numerous legitimate marketing and tracking links to receive disproportionately high security scores.

The scoring implementation was corrected to use the highest individual suspicious URL score rather than the cumulative score of every suspicious URL.

A regression test was added to prevent this issue from recurring.

| Regression Scenario | Result |
|---|---:|
| Suspicious URLs | 20 |
| Individual URL risk score | 1 |
| Previous cumulative score | 20 |
| Corrected URL risk score | 1 |
| Corrected risk classification | Low |

This correction reduces risk inflation without removing individual suspicious URL indicators from the security analysis.

However, it may also reduce sensitivity to messages containing multiple independently suspicious links.

## Security Decision Priority

The sorting engine prioritizes security risk over machine learning classification.

| Priority | Condition | Decision |
|---|---|---|
| 1 | High security risk | Suspected phishing |
| 2 | Medium security risk | Review |
| 3 | Model spam score >= 0.95 | Spam |
| 4 | Model spam score >= 0.50 | Review |
| 5 | Remaining messages | Inbox |

The application uses conservative review thresholds to reduce the potential impact of uncertain classifications.

No category automatically triggers mailbox modification.

## Privacy and Data Handling

EmailSorter processes email content locally.

The application does not require external AI inference services.

### Data Processing

Email information processed in memory includes:

- Message identifiers
- Sender information
- Recipient information
- Subject lines
- Message bodies
- Email headers
- Extracted URLs
- Classification results
- Security indicators

Raw email content is not intentionally written to persistent security event logs.

Complete classification results are transferred locally from Python to TypeScript through subprocess standard input.

The logger selects a limited set of fields for persistent storage.

## Security Event Logging

Location: `typescript/logger.ts`

Security events are stored using JSON Lines format.

Default storage location:

`logs/spam.jsonl`

### Persisted Fields

| Field | Purpose |
|---|---|
| timestamp | Event creation time |
| event_id | Unique event identifier |
| category | Email classification |
| reason | Classification explanation |
| spam_probability | Model spam score |
| risk_level | Security risk classification |
| risk_score | Combined security score |
| suspicious_links | Number of suspicious URLs |
| indicators | Detected security indicators |

### Excluded Fields

The logger does not intentionally persist:

- Email passwords
- Sender addresses
- Recipient addresses
- Subject lines
- Message bodies
- Message identifiers
- Complete email headers
- Extracted URL destinations
- Raw email content

Event identifiers are generated using UUIDs rather than email identifiers.

Inbox classifications are excluded from persistent event logging.

The logger expects classification reasons and indicators to originate from trusted application components.

## Cross-Language Input Validation

Python communicates with the TypeScript logger using JSON.

The logger validates fields required for event processing before writing records.

Validation includes:

- Supported email categories.
- Supported security risk levels.
- Valid numeric model scores.
- Non-negative integer risk scores.
- Non-negative suspicious URL counts.
- Valid security indicator arrays.
- Required classification information.

Invalid JSON and unsupported field values are rejected.

Validation failures return an error to the Python application.

The current implementation validates consumed fields rather than enforcing a complete external API schema.

## Filesystem Security

Local security logs are protected using restricted filesystem permissions.

| Resource | Permissions |
|---|---|
| logs/ | 0700 |
| logs/spam.jsonl | 0600 |

These permissions restrict access to the owning user under normal Linux filesystem permission enforcement.

Existing files may require manual permission correction.

```bash
chmod 700 logs
chmod 600 logs/spam.jsonl
```

Logs are not encrypted at rest by EmailSorter.

System administrators and privileged processes may retain access.

## Repository Security

Generated and potentially sensitive local resources are excluded from current Git tracking.

Excluded resources include:

- Local security logs
- Training datasets
- Processed dataset files
- Model checkpoints
- Python virtual environments
- Environment configuration files
- Credential files
- Node.js dependencies
- Compiled application output
- Local IDE configuration

Git exclusion rules reduce the likelihood of accidental disclosure.

They do not remove files that were previously committed to repository history.

## Model Security

Model checkpoints are loaded using PyTorch with weights_only enabled.

This restricts checkpoint deserialization compared with unrestricted object loading.

Only trusted model checkpoints should be loaded.

Additional model security considerations include:

- Training data integrity.
- Model checkpoint integrity.
- Dependency security.
- Adversarial email content.
- Data poisoning.
- Model overconfidence.

Cryptographic model signing and checkpoint integrity verification are not implemented in version 1.0.0.

## Security Testing

Security-related functionality is covered by automated regression and integration tests.

| Testing Area | Passed |
|---|---:|
| Email ingestion | 7 |
| IMAP communication | 15 |
| Security detection | 24 |
| Sorting decisions | 20 |
| Python-TypeScript integration | 9 |
| Total security-related and supporting tests | 75 |

The complete application regression suite contains 118 passing tests.

Security test coverage includes:

- Read-only mailbox selection.
- Non-modifying message retrieval.
- Authentication failure handling.
- Suspicious URL detection.
- Phishing indicator detection.
- Reply-To domain comparison.
- Malformed URL handling.
- Risk score inflation prevention.
- Security decision priority.
- Invalid JSON rejection.
- Invalid classification rejection.
- Sensitive email metadata exclusion.
- Unique event identifier generation.

Live Gmail integration was also verified separately.

Automated functional testing does not constitute an independent security audit or penetration test.

## Threat Model

| Threat | Implemented Mitigation |
|---|---|
| Network interception | SSL/TLS encryption |
| Credential exposure in terminal output | Hidden password input |
| Accidental mailbox modification | Read-only IMAP access |
| Suspicious URL interaction | Passive local analysis |
| Sensitive information in logs | Selective event persistence |
| Invalid logger input | Field validation |
| Unauthorized local log access | Restricted filesystem permissions |
| Excessive URL risk accumulation | Maximum individual URL scoring |
| Uncertain model classification | Review category |
| Unsafe checkpoint deserialization | Restricted PyTorch checkpoint loading |

These mitigations reduce specific risks but do not eliminate all possible attack scenarios.

## Security Limitations

EmailSorter does not currently implement:

- Attachment malware scanning.
- Dynamic malware analysis.
- URL reputation services.
- DNS-based threat intelligence.
- SPF, DKIM, or DMARC verification.
- OAuth 2.0 authentication.
- Encrypted event storage.
- Cryptographic checkpoint signing.
- Automated dependency vulnerability monitoring.
- Dedicated phishing dataset evaluation.
- Automatic threat quarantine.
- Enterprise security information and event management integration.

EmailSorter should not be treated as a replacement for enterprise email security infrastructure.

## Security Status

Application version: 1.0.0

Security model: Machine learning and heuristic analysis

Mailbox access: Read-only

URL analysis: Passive and local

Event storage: Local JSONL

Independent security audit: Not performed

Developer: ZeroPower-X Consulting LLC

