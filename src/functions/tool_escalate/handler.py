from __future__ import annotations

from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    A stubbed escalation tool.
    In production, this would create a ticket, notify on-call, etc.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest") or ""

    result = {
        "tool": "escalation",
        "observations": [
            "Escalation requested or high-friction intent detected.",
            "Prepared a summary for a human agent.",
        ],
        "summaryForHuman": {
            "issue": user_request,
            "recommended_next_step": "Assign to Tier-2 agent and request account + service address verification.",
        },
        "resolved": False,
    }
    return result

