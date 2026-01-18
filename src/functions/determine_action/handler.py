from __future__ import annotations

import re

from aws_lambda_powertools import Logger

logger = Logger()


def _classify_action_type(user_request: str) -> str:
    """
    Very small deterministic router.
    Later we’ll improve routing using a model-coordinator Lambda (Batch D).
    """
    text = (user_request or "").strip().lower()
    if not text:
        return "troubleshoot"

    if re.search(r"\b(bill|billing|invoice|charge|charged|refund|payment)\b", text):
        return "billing"
    if re.search(r"\b(agent|human|supervisor|manager|complaint|cancel)\b", text):
        return "escalate"
    return "troubleshoot"


def lambda_handler(event, context):  # noqa: ARG001
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest") or ""

    action_type = _classify_action_type(user_request)
    return {"actionType": action_type}

