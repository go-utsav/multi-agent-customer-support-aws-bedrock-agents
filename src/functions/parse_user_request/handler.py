from __future__ import annotations

from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Parse the inbound user request into a normalized shape for the workflow.

    Expected Step Functions payload shape:
      { "input": { ... } }
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})

    user_input = (
        inp.get("userInput")
        or inp.get("inputText")
        or inp.get("message")
        or inp.get("text")
        or ""
    )

    conversation_history = inp.get("conversationHistory") or []

    return {
        "userRequest": user_input,
        "conversationHistory": conversation_history,
        "actionResults": inp.get("actionResults") or {},
    }

