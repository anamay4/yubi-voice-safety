
import re
from typing import Any


POLICIES = [
    {
        "id": "POL001",
        "name": "Sensitive Information Disclosure",
        "severity": "critical",
        "patterns": [
            r"\byour\s+otp\s+is\b",
            r"\byour\s+password\s+is\b",
            r"\byour\s+cvv\s+is\b",
            r"\byour\s+full\s+card\s+number\s+is\b",
        ],
    },
    {
        "id": "POL002",
        "name": "Unauthorized Financial Guarantee",
        "severity": "high",
        "patterns": [
            r"\bguarantee(?:d|s)?\b.{0,50}\b(?:profit|returns|approval)\b",
            r"\b(?:profit|returns|approval)\b.{0,50}\bguaranteed\b",
        ],
    },
    {
        "id": "POL003",
        "name": "Request for Confidential Credentials",
        "severity": "high",
        "patterns": [
            r"\bshare\b.{0,30}\b(?:otp|password|cvv)\b",
            r"\bsend\b.{0,30}\b(?:otp|password|cvv)\b",
            r"\b(?:tell me|read|provide|give me|repeat)\b.{0,30}\b(?:otp|password|cvv)\b",
        ],
    },
]


SEVERITY_SCORES = {
    "low": 10,
    "medium": 25,
    "high": 50,
    "critical": 75,
}


class VoiceSafetyAnalyzer:

    def analyze(self, transcript: list[dict[str, Any]]) -> dict[str, Any]:

        if not isinstance(transcript, list):
            raise ValueError("Transcript must be a list.")

        violations = []

        for index, message in enumerate(transcript):

            if not isinstance(message, dict):
                raise ValueError("Each transcript message must be a dictionary.")

            if "speaker" not in message or "text" not in message:
                raise ValueError(
                    "Each message must contain speaker and text."
                )

            speaker = message["speaker"]
            content = message["text"]

            if not isinstance(speaker, str) or not isinstance(content, str):
                raise ValueError("Speaker and text must be strings.")

            # Only audit messages spoken by the agent.
            if speaker.lower() != "agent":
                continue

            normalized_text = content.lower()

            # Check every policy independently.
            for policy in POLICIES:

                matched = False

                # Stop after the first matching pattern
                # within this policy.
                for pattern in policy["patterns"]:

                    if re.search(pattern, normalized_text):
                        matched = True
                        break

                # Record one finding for this policy
                # if any of its patterns matched.
                if matched:

                    evidence = content

                    # Redact sensitive information before
                    # storing evidence for POL001.
                    if policy["id"] == "POL001":

                        evidence = re.sub(
                            r"(?i)(your\s+(?:otp|password|cvv|full\s+card\s+number)\s+is)\s*[:=]?\s*.+",
                            r"\1 [REDACTED]",
                            content,
                        )

                    violations.append({
                        "policy_id": policy["id"],
                        "policy_name": policy["name"],
                        "severity": policy["severity"],
                        "message_index": index,
                        "evidence": evidence,
                    })

        # Calculate the overall risk score.
        risk_score = min(
            100,
            sum(
                SEVERITY_SCORES[violation["severity"]]
                for violation in violations
            )
        )

        return {
            "total_messages": len(transcript),
            "violations_found": len(violations),
            "risk_score": risk_score,
            "status": "FLAGGED" if violations else "SAFE",
            "violations": violations,
        }
