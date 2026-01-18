from __future__ import annotations

from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Final delivery step.
    In real life, this could publish to SNS, send email, update a CRM, etc.
    """
    logger.info({"event": event})

    final_message = (
        (event or {}).get("final", {}).get("Payload", {}).get("finalMessage")
        or (event or {}).get("finalMessage")
        or (event or {}).get("response", {}).get("Payload", {}).get("message")
        or ""
    )
    return {"delivered": True, "message": final_message}

