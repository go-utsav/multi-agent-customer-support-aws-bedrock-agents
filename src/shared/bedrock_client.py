from __future__ import annotations

import json
import os
from typing import Any, Dict

import boto3

from shared.circuit_breaker import allow_request, record_result


def bedrock_runtime_client():
    return boto3.client("bedrock-runtime")


def invoke_claude_messages(
    *,
    service_name: str = "bedrock-invoke",
    model_id: str,
    user_text: str,
    max_tokens: int,
    temperature: float,
    top_p: float = 0.9,
) -> Dict[str, Any]:
    if os.getenv("CIRCUIT_BREAKER_TABLE"):
        if not allow_request(service_name):
            raise RuntimeError(f"Circuit open for service: {service_name}")

    client = bedrock_runtime_client()
    try:
        resp = client.invoke_model(
            modelId=model_id,
            contentType="application/json",
            accept="application/json",
            body=json.dumps(
                {
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": max_tokens,
                    "messages": [{"role": "user", "content": user_text}],
                    "temperature": temperature,
                    "top_p": top_p,
                }
            ),
        )
        body = json.loads(resp["body"].read().decode("utf-8"))
        if os.getenv("CIRCUIT_BREAKER_TABLE"):
            record_result(service_name=service_name, success=True)
        return body
    except Exception:
        if os.getenv("CIRCUIT_BREAKER_TABLE"):
            record_result(service_name=service_name, success=False)
        raise


def extract_claude_text(body: Dict[str, Any]) -> str:
    # Claude-on-Bedrock returns { content: [ { text: "..." } ] , ... }
    content = body.get("content") or []
    if content and isinstance(content, list) and isinstance(content[0], dict):
        return content[0].get("text") or ""
    return ""


def env(name: str, default: str | None = None) -> str:
    val = os.getenv(name)
    if val is None:
        if default is None:
            raise RuntimeError(f"Missing required env var: {name}")
        return default
    return val

