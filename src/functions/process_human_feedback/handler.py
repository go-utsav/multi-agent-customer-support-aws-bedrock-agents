from __future__ import annotations

import os

import boto3
from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Apply human decision to the response payload.
    """
    logger.info({"event": event})

    table_name = os.environ["HUMAN_TASKS_TABLE"]
    table = boto3.resource("dynamodb").Table(table_name)

    task_id = (
        (event or {}).get("humanTask", {}).get("Payload", {}).get("taskId")
        or (event or {}).get("humanTask", {}).get("taskId")
        or (event or {}).get("taskId")
    )
    decision = (event or {}).get("reviewStatus", {}).get("Payload", {}).get("decision") or (event or {}).get(
        "decision"
    )

    if not task_id:
        return {"decision": "REJECTED", "finalMessage": "Unable to process: missing review task id."}

    if decision not in {"APPROVED", "REJECTED"}:
        # If decision missing, keep waiting logic outside; default to REJECTED for safety.
        decision = "REJECTED"

    # Persist final decision
    table.update_item(
        Key={"taskId": task_id},
        UpdateExpression="SET #s = :s",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": decision},
    )

    # Pull the original payload and response (if any)
    item = (table.get_item(Key={"taskId": task_id}).get("Item") or {})
    original = item.get("payload") or {}

    proposed = (original.get("response") or {}).get("Payload") or original.get("response") or {}
    proposed_text = proposed.get("message") or proposed.get("body") or ""

    if decision == "APPROVED":
        return {"decision": decision, "finalMessage": proposed_text or "Approved."}
    return {"decision": decision, "finalMessage": "Your request requires human support. A support agent will contact you shortly."}

