from __future__ import annotations

import json
import os

from aws_lambda_powertools import Logger

from shared.bedrock_client import extract_claude_text, invoke_claude_messages
from shared.timeout import SoftTimeoutError, with_soft_timeout

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Reasoning agent: looks at user request + action result + conversation history,
    and decides whether more actions are needed.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_request = inp.get("userRequest", "")
    action_result = (event or {}).get("actionResult") or inp.get("actionResult") or {}
    conversation_history = inp.get("conversationHistory") or []

    prompt = f"""You are a reasoning agent that analyzes customer support interactions.

User Request: {user_request}

Action Results: {json.dumps(action_result, indent=2)}

Previous Conversation: {json.dumps(conversation_history, indent=2)}

Based on the above information:
1. What is the customer's core issue?
2. Has the action taken resolved the issue? If not, why?
3. What should be the next step?
4. Is additional action needed? Answer with YES or NO at the end.
"""

    model_id = os.getenv("CLAUDE_SONNET_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")
    def _call():
        return invoke_claude_messages(
            service_name="reasoning",
            model_id=model_id,
            user_text=prompt,
            max_tokens=800,
            temperature=0.2,
            top_p=0.9,
        )

    try:
        body = with_soft_timeout(10.0, _call)
    except SoftTimeoutError:
        # Graceful degradation: ask for simpler input / defer action
        return {
            "reasoning": "Reasoning timed out. Additional action needed: NO",
            "needMoreActions": False,
            "userRequest": user_request,
            "actionResults": action_result,
            "conversationHistory": conversation_history,
        }
    reasoning_text = extract_claude_text(body)

    need_more_actions = "additional action needed" in reasoning_text.lower() or reasoning_text.strip().lower().endswith("yes")

    return {
        "reasoning": reasoning_text,
        "needMoreActions": need_more_actions,
        "userRequest": user_request,
        "actionResults": action_result,
        "conversationHistory": conversation_history,
    }

