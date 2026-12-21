
# Installation Guide

## Overview

This guide provides instructions for installing, configuring, training, testing, and running EmailSorter on a Linux-based system.

EmailSorter supports CPU execution and NVIDIA CUDA acceleration.

## System Requirements

### Software

| Component | Tested Version |
|---|---|
| Operating System | Ubuntu 24.04 LTS |
| Python | 3.12.3 |
| Node.js | 18.19.1 |
| TypeScript | 7.1.2 |
| PyTorch | 2.16.0 |
| Pandas | 3.1.2 |
| Pytest | 9.2.0 |
| tsx | 4.23.16 |
| Git | Required |

These versions describe the development environment. Compatibility with other versions has not been fully verified.

Node.js 18 has reached end of life. A supported Node.js LTS version is recommended for new installations, subject to compatibility testing.

### Development Hardware

EmailSorter was developed and tested using the following hardware:

| Component | Configuration |
|---|---|
| Processor | Intel Core i7-4790K |
| Memory | 32 GB DDR3 |
| Graphics Card | NVIDIA GeForce RTX 2070 SUPER |
| GPU Memory | 8 GB |
| GPU Acceleration | CUDA 13.2 |

An NVIDIA GPU is optional. EmailSorter automatically falls back to CPU execution when CUDA is unavailable.

## 1. Install System Dependencies

For Ubuntu-based systems:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip curl tar
```

Install a supported version of Node.js and npm using the official Node.js installation instructions:

https://nodejs.org/en/download

Verify the installations:

```bash
git --version
python3 --version
node --version
npm --version
```

## 2. Clone the Repository

```bash
git clone https://github.com/Kade710/EmailSorter.git
cd EmailSorter
```

All remaining commands should be executed from the repository root unless otherwise specified.

## 3. Configure the Python Environment

Create an isolated Python virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment:

```bash
source .venv/bin/activate
```

Verify the interpreter:

```bash
which python
python --version
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Verify dependency integrity:

```bash
python -m pip check
```

## 4. Install TypeScript Dependencies

Install dependencies using the repository lockfile:

```bash
npm ci
```

Verify TypeScript configuration:

```bash
npm run check
```

Compile TypeScript:

```bash
npm run build
```

Compiled JavaScript files are generated inside the `dist/` directory.

## 5. Verify PyTorch and CUDA

Check the installed PyTorch version and GPU availability:

```bash
python - <<'PY'
import torch

print("PyTorch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
print("CUDA version:", torch.version.cuda)

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
else:
    print("Using CPU execution")
PY
```

For NVIDIA systems, verify driver availability:

```bash
nvidia-smi
```

If CUDA is unavailable, consult the official PyTorch installation instructions:

https://pytorch.org/get-started/locally/

Select a PyTorch build compatible with the installed NVIDIA driver.

CUDA is not required to run EmailSorter.

## 6. Initialize Local Directories

Generated datasets, model checkpoints, and security logs are not distributed with the repository.

Create the required directories:

```bash
mkdir -p datasets/raw/ham
mkdir -p datasets/raw/spam
mkdir -p datasets/processed
mkdir -p models
mkdir -p logs
```

Restrict access to local security logs:

```bash
chmod 700 logs
```

## 7. Download the Training Dataset

EmailSorter uses the Apache SpamAssassin Public Corpus.

Dataset source:

https://spamassassin.apache.org/old/publiccorpus/

Create a temporary download directory:

```bash
DOWNLOAD_DIR=$(mktemp -d)
```

Download the required archives:

```bash
curl -fL \
https://spamassassin.apache.org/old/publiccorpus/20030228_easy_ham.tar.bz2 \
-o "$DOWNLOAD_DIR/easy_ham.tar.bz2"

curl -fL \
https://spamassassin.apache.org/old/publiccorpus/20030228_hard_ham.tar.bz2 \
-o "$DOWNLOAD_DIR/hard_ham.tar.bz2"

curl -fL \
https://spamassassin.apache.org/old/publiccorpus/20030228_spam.tar.bz2 \
-o "$DOWNLOAD_DIR/spam.tar.bz2"
```

Extract the archives:

```bash
tar -xjf "$DOWNLOAD_DIR/easy_ham.tar.bz2" \
-C "$DOWNLOAD_DIR"

tar -xjf "$DOWNLOAD_DIR/hard_ham.tar.bz2" \
-C "$DOWNLOAD_DIR"

tar -xjf "$DOWNLOAD_DIR/spam.tar.bz2" \
-C "$DOWNLOAD_DIR"
```

Copy legitimate email samples:

```bash
cp "$DOWNLOAD_DIR"/easy_ham/[0-9]* \
datasets/raw/ham/

cp "$DOWNLOAD_DIR"/hard_ham/[0-9]* \
datasets/raw/ham/
```

Copy spam email samples:

```bash
cp "$DOWNLOAD_DIR"/spam/[0-9]* \
datasets/raw/spam/
```

Verify the dataset:

```bash
find datasets/raw/ham -type f -name '[0-9]*' | wc -l
find datasets/raw/spam -type f -name '[0-9]*' | wc -l
```

Expected original sample counts:

| Category | Samples |
|---|---:|
| Legitimate emails | 2,750 |
| Spam emails | 500 |
| Total | 3,250 |

Treat downloaded email samples as untrusted data. Do not execute attachments or navigate to URLs contained within the corpus.

## 8. Build the Processed Dataset

Execute the dataset construction workflow:

```bash
python - <<'PY'
from src.preprocessing.dataset_builder import DatasetBuilder

builder = DatasetBuilder()
results = builder.build()

for key, value in results.items():
    print(f"{key}: {value}")
PY
```

Reference dataset construction results:

| Category | Samples |
|---|---:|
| Total processed | 3,196 |
| Legitimate emails | 2,719 |
| Spam emails | 477 |
| Training | 2,556 |
| Validation | 320 |
| Testing | 320 |

The dataset builder removes empty messages, exact duplicate text, and conflicting labels before performing stratified dataset splitting.

Verify the generated files:

```bash
ls -lh datasets/processed/
```

Expected files:

```text
train.csv
validation.csv
test.csv
```

## 9. Train the Neural Network

Execute:

```bash
python -m src.classification.train_model
```

The training workflow performs:

- Training dataset loading
- Vocabulary construction
- Bag-of-words encoding
- Class weight calculation
- Neural network initialization
- CPU or CUDA device selection
- Model training
- Validation evaluation
- Checkpoint storage

Training configuration:

| Parameter | Value |
|---|---|
| Maximum vocabulary | 5,000 |
| Hidden units | 128 |
| Output classes | 2 |
| Learning rate | 0.001 |
| Epochs | 20 |
| Batch size | 32 |
| Optimizer | Adam |
| Random seed | 42 |

Verify the trained model:

```bash
ls -lh models/email_classifier.pt
```

The trained model must exist before running the main application.

Only load trusted model checkpoints.

## 10. Evaluate the Neural Network

Execute:

```bash
python -m src.classification.evaluate_model
```

Reference evaluation results:

| Metric | Result |
|---|---:|
| Test samples | 320 |
| Accuracy | 97.81% |
| Precision | 88.68% |
| Recall | 97.92% |
| F1 score | 93.07% |
| False positive rate | 2.21% |

Results may vary depending on hardware, software versions, dataset contents, and numerical execution differences.

## 11. Execute Automated Tests

Run the complete regression suite:

```bash
python -m pytest tests/ -v
```

For a shorter output:

```bash
python -m pytest tests/ -q
```

The development environment recorded:

```text
118 passed
```

CUDA-specific tests may be skipped on systems without compatible GPU acceleration.

Python-TypeScript integration tests require Node.js and the installed TypeScript dependencies.

Verify TypeScript:

```bash
npm run check
npm run build
```

## 12. Configure Gmail Authentication

EmailSorter supports Gmail authentication using an app password for eligible Google accounts.

Configuration instructions are available in:

[Gmail Setup Guide](gmail-setup.md)

Default Gmail connection settings:

| Setting | Value |
|---|---|
| IMAP host | imap.gmail.com |
| Port | 993 |
| Encryption | SSL/TLS |
| Authentication | App password |
| Mailbox access | Read-only |

Never store email credentials in source code or commit them to Git.

## 13. Run EmailSorter

Start the application:

```bash
python main.py
```

Process five emails:

```bash
python main.py --limit 5
```

Specify an email folder:

```bash
python main.py --folder INBOX --limit 20
```

Specify a compatible IMAP server:

```bash
python main.py --host imap.example.com --limit 10
```

Display available arguments:

```bash
python main.py --help
```

The application prompts for an email address and password.

Password input is hidden from terminal display.

EmailSorter does not automatically move, delete, or modify email messages.

## 14. Generate Security Reports

Execute:

```bash
npm run report
```

The reporting dashboard displays:

- Total logged events
- Invalid log entries
- Review classifications
- Spam classifications
- Suspected phishing classifications
- Security risk distribution
- Average model spam score
- Average security risk score
- Suspicious link counts
- Detected security indicators

Security event records are stored locally in:

```text
logs/spam.jsonl
```

The dashboard summarizes logged events rather than all processed emails.

## 15. Configure Visual Studio Code

Install the Python and Pylance extensions.

Open the command palette:

```text
Ctrl + Shift + P
```

Select:

```text
Python: Select Interpreter
```

Choose the virtual environment created for EmailSorter:

```text
.venv/bin/python
```

If packages are installed in a different virtual environment, select that environment's Python executable instead.

Reload the editor if import warnings persist:

```text
Developer: Reload Window
```

Verify the selected terminal environment:

```bash
which python
python -m pip check
```

## Troubleshooting

### Python Command Not Found

Activate the virtual environment:

```bash
source .venv/bin/activate
```

### Missing Python Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### Missing TypeScript Dependencies

```bash
npm ci
npm run check
```

### Model Checkpoint Not Found

Build the dataset and train the neural network:

```bash
python -m src.classification.train_model
```

### CUDA Unavailable

Verify the NVIDIA driver:

```bash
nvidia-smi
```

Check PyTorch CUDA availability:

```bash
python -c "import torch; print(torch.cuda.is_available())"
```

EmailSorter automatically uses the CPU when CUDA is unavailable.

### Gmail Authentication Failure

Verify that the Google account supports app passwords and that the correct credentials are being supplied.

See [Gmail Setup Guide](gmail-setup.md).

### Pylance Import Warnings

Verify that VS Code and the terminal are using the same Python virtual environment.

### TypeScript Compilation Errors

```bash
npm ci
npm run check
npm run build
```

## Installation Verification Checklist

- [ ] Python environment configured
- [ ] Python dependencies installed
- [ ] TypeScript dependencies installed
- [ ] Dependency integrity verified
- [ ] Dataset downloaded
- [ ] Processed dataset generated
- [ ] Neural network trained
- [ ] Model checkpoint created
- [ ] Model evaluation completed
- [ ] Automated tests executed
- [ ] TypeScript type checking completed
- [ ] TypeScript compilation completed
- [ ] Email authentication configured
- [ ] EmailSorter successfully executed
- [ ] Reporting dashboard verified

## Installation Status

Application version: 1.0.0

Deployment type: Local command-line application

Supported processing: CPU and NVIDIA CUDA

Developer: ZeroPower-X Consulting LLC

