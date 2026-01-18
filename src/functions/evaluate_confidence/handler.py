from __future__ import annotations

import os

from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Lightweight confidence/sensitivity placeholder.

    Batch E will route HIGH sensitivity to a human review workflow.
    For now: mark sensitive if request includes payment/password/PII-like terms.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest") or ""

    text = user_request.lower()
    sensitivity = "LOW"
    if any(k in text for k in ["password", "otp", "credit card", "card number", "ssn", "aadhar", "upi", "bank"]):
        sensitivity = "HIGH"

    # A simple numeric confidence placeholder (0..1)
    confidence = 0.95 if sensitivity == "LOW" else 0.4

    return {
        "confidence": confidence,
        "sensitivity": sensitivity,
        "model": os.getenv("TITAN_MODEL_ID", "amazon.titan-text-express-v1"),
    }

