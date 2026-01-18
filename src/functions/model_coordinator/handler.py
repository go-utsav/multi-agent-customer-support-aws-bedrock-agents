from __future__ import annotations

import json
import os

from aws_lambda_powertools import Logger

from shared.bedrock_client import extract_claude_text, invoke_claude_messages

logger = Logger()


def determine_task_type(user_input: str) -> str:
    """
    Simple deterministic classifier to keep the project runnable without extra models.
    Titan-based classification is added later as an optional enhancement.
    """
    text = (user_input or "").lower()
    if any(k in text for k in ["classify", "category", "intent"]):
        return "classification"
    if "?" in text:
        return "qa"
    if any(k in text for k in ["write", "generate", "draft", "email"]):
        return "generation"
    return "general"


def lambda_handler(event, context):  # noqa: ARG001
    """
    Model coordination system: pick a model based on task type.
    """
    logger.info({"event": event})

    inp = (event or {}).get("input", event or {})
    user_input = inp.get("userInput") or inp.get("userRequest") or ""

    task_type = determine_task_type(user_input)

    titan_id = os.getenv("TITAN_MODEL_ID", "amazon.titan-text-express-v1")
    sonnet_id = os.getenv("CLAUDE_SONNET_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")
    haiku_id = os.getenv("CLAUDE_HAIKU_MODEL_ID", "anthropic.claude-3-haiku-20240307-v1:0")

    if task_type == "qa":
        model_id = haiku_id
        temperature = 0.2
        max_tokens = 500
    elif task_type == "generation":
        model_id = sonnet_id
        temperature = 0.7
        max_tokens = 900
    elif task_type == "classification":
        # For simplicity, we keep using Claude here; Titan text format differs.
        model_id = sonnet_id
        temperature = 0.0
        max_tokens = 100
    else:
        model_id = sonnet_id
        temperature = 0.4
        max_tokens = 600

    prompt = f"""You are a router agent.
Task type: {task_type}
User input: {user_input}

Return a JSON object with keys: taskType, modelId, shortPlan.
"""

    body = invoke_claude_messages(
        service_name="model-coordinator",
        model_id=model_id,
        user_text=prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=0.9,
    )
    text = extract_claude_text(body)

    # Best-effort parse; fall back to raw text
    try:
        parsed = json.loads(text)
        return {"taskType": task_type, "selection": parsed}
    except Exception:
        return {"taskType": task_type, "selection": {"raw": text, "modelId": model_id}}

