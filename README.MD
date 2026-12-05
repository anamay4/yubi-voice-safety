
# Yubi Voice Safety — AI Voice Agent Safety & Invariant Verification

## Overview

Yubi Voice Safety is a prototype framework for auditing AI voice-agent conversations. It analyzes conversation transcripts, identifies potential policy violations, calculates a risk score, and stores audit results for review.

## Features

- Detects potential disclosure of sensitive information.
- Detects unauthorized financial guarantees.
- Detects requests for confidential credentials.
- Calculates a risk score for flagged conversations.
- Exposes a REST API using FastAPI.
- Stores audit records using SQLAlchemy and SQLite.
- Provides a Streamlit dashboard for reviewing audit results.
- Rejects duplicate call IDs.
- Includes automated tests and performance benchmarks.

## Project Structure

```text
yubi-voice-safety/
├── dashboard/
│   └── app.py
├── data/
├── src/
│   ├── api/
│   ├── database/
│   ├── engine/
│   └── services/
├── tests/
├── benchmark.py
├── test_concurrency.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.13
- pip

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run the API

```powershell
uvicorn src.api.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

## Run the Dashboard

Open another terminal, activate the virtual environment, and run:

```powershell
streamlit run dashboard/app.py
```

## Run Tests

```powershell
pytest -v
```

## Run Performance Benchmark

```powershell
python benchmark.py
```

## Run Concurrency Test

Start the API first, then run:

```powershell
python test_concurrency.py
```

## Current Limitations

- Policy detection currently uses predefined regular-expression rules.
- The prototype does not yet perform semantic analysis of every possible policy violation.
- Performance benchmarks measure the analyzer locally, not a production deployment.
- Production-scale operation requires additional load testing, monitoring, and deployment validation.

## Project Status

Prototype developed for the Yubi Engineering Campus Challenge.
