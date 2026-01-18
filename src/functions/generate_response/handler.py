from __future__ import annotations

import json
import os

from aws_lambda_powertools import Logger

from shared.bedrock_client import extract_claude_text, invoke_claude_messages
from shared.timeout import SoftTimeoutError, with_soft_timeout

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Generate a customer-facing response using the latest context.
    For now this uses a single general-purpose model; Batch D will add model coordination.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest") or ""
    conversation_history = inp.get("conversationHistory") or []
    action_result = (event or {}).get("actionResult") or inp.get("actionResult") or {}
    reasoning = (event or {}).get("reasoning") or inp.get("reasoning") or {}

    prompt = f"""You are a customer support agent for an internet service provider.
Help customers troubleshoot their issues by asking clarifying questions and providing step-by-step solutions.

User Request: {user_request}

Tool/Action Result: {json.dumps(action_result, indent=2)}

Reasoning Notes: {json.dumps(reasoning, indent=2)}

Conversation History: {json.dumps(conversation_history, indent=2)}

Write a helpful response. If you need information, ask 1-2 clarifying questions.
"""

    model_id = os.getenv("CLAUDE_SONNET_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")
    def _call():
        return invoke_claude_messages(
            service_name="response-generation",
            model_id=model_id,
            user_text=prompt,
            max_tokens=700,
            temperature=0.4,
            top_p=0.9,
        )

    try:
        body = with_soft_timeout(10.0, _call)
    except SoftTimeoutError:
        return {
            "message": "The model is taking too long to respond. Please try a simpler query.",
            "sensitivity": "LOW",
        }
    text = extract_claude_text(body)

    return {
        "message": text,
        "sensitivity": "LOW",
    }

