from __future__ import annotations

from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    A stubbed “tool” that simulates billing checks.
    Real implementations would query a billing system and redact sensitive data.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest") or ""

    result = {
        "tool": "billing",
        "observations": [
            "Detected billing-related keywords in the request.",
            "Recommended verifying last invoice line items and recent plan changes.",
            "Offered to escalate to billing specialist if charges look incorrect.",
        ],
        "userRequest": user_request,
        "resolved": False,
    }
    return result

