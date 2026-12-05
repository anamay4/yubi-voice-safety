
# Yubi Engineering Campus Challenge Submission

## 1. Problem Definition

**Problem 4: AI Voice Agent Safety & Invariant Verification**

Autonomous voice agents can produce responses that violate safety policies, disclose sensitive information, or make unauthorized financial guarantees. This project implements a prototype auditing framework to identify selected policy violations in voice-agent conversation transcripts.

## 2. Approach and Use Case

The system analyzes conversation transcripts and checks messages spoken by the AI agent against predefined policy rules.

It currently checks for:
- Sensitive information disclosure, including OTPs, passwords, CVVs, and full card numbers.
- Unauthorized financial guarantees involving profits, returns, or approvals.
- Requests for confidential credentials.

Each detected violation is assigned a severity. The system calculates an aggregate risk score capped at 100 and classifies the conversation as SAFE or FLAGGED.

## 3. Architecture

The project uses the following components:

- **FastAPI:** Provides endpoints for submitting transcripts and retrieving audit records.
- **Analysis engine:** Applies independent regular-expression policy checks.
- **SQLAlchemy and SQLite:** Persist audit records and enforce unique call IDs.
- **Streamlit:** Displays audit statistics, risk scores, and violation details.
- **Pytest:** Tests the analyzer, API behavior, validation, and persistence.

The `/analyze` endpoint accepts a call ID and transcript. It analyzes the transcript, rejects duplicate call IDs, and saves the result. The `/audits` endpoint retrieves stored records.

## 4. Invariants and Edge Cases

The implementation enforces these invariants:

- Only agent messages are evaluated.
- Every configured policy is checked independently.
- Multiple different policies can be detected in one message.
- A call ID must be unique.
- Sensitive values matched by the current POL001 redaction rule are not returned in stored evidence.
- Risk scores cannot exceed 100.
- Invalid request structures are rejected through validation.

The database uniqueness constraint provides an additional safeguard against duplicate records during concurrent requests. The API handles database integrity errors and returns HTTP 409 for duplicate call IDs.

## 5. Testing and Empirical Benchmarks

The automated test suite currently passes **27 tests**.

A local concurrency experiment submitted ten simultaneous requests using the same call ID. The observed result was one HTTP 200 response, nine HTTP 409 responses, and zero other responses.

The analyzer was benchmarked with 2,000 sequential executions per transcript size:

| Messages | Average latency | P95 latency |
|---:|---:|---:|
| 6 | 0.0296 ms | 0.0471 ms |
| 50 | 0.2250 ms | 0.4100 ms |
| 100 | 0.4809 ms | 0.7867 ms |
| 500 | 2.0940 ms | 2.5103 ms |
| 1,000 | 4.0511 ms | 4.7943 ms |

These measurements cover the analyzer alone in a local sequential benchmark. They do not establish production API capacity or prove support for 100,000 daily calls.

## 6. Tradeoffs and Scalability Limits

Regular expressions provide a lightweight and explainable starting point, but they can miss paraphrases and context-dependent violations or produce false positives.

SQLite is suitable for this prototype but would need to be replaced or supplemented by a production database for a larger deployment. Further work would include semantic policy detection, stronger secret redaction, distributed load testing, monitoring, and queue-based processing.

## 7. AI Assistance Audit Log

AI assistance was used during development for code suggestions, debugging, test design, and documentation.

**Flawed AI-generated logic:** An earlier analyzer implementation had incorrect control flow that could record violations even when a policy did not match. Testing exposed false positives. The logic was corrected by introducing a per-policy match flag and recording a violation only when at least one pattern for that policy matches.

The corrected implementation was tested with safe messages, individual policy violations, and multiple policies in one message.

## 8. Submission Details


## 8. Submission Details

- **Full Name:Anamay Rai
- **College Roll Number:23BKT0087
- **Problem Identifier:Problem 4
- **Problem Title: AI Voice Agent Safety & Invariant Verification
-GitHub Repository: https://github.com/anamay4/yubi-voice-safety
- **Frozen Target Commit SHA: deb48d0bab2706701fe1e740a7e3b6d102fce31c
