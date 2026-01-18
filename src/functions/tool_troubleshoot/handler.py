from __future__ import annotations

from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    A stubbed “tool” that simulates troubleshooting checks.
    In a real system, this could call network monitoring APIs, ticketing systems, etc.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest") or ""

    result = {
        "tool": "troubleshooting",
        "observations": [
            "Asked user to reboot modem/router.",
            "Suggested checking if issue occurs on multiple devices.",
            "Suggested running a speed test and sharing results.",
        ],
        "userRequest": user_request,
        "resolved": False,
    }
    return result

