from __future__ import annotations

import os

import boto3
from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    logger.info({"event": event})

    table_name = os.environ["HUMAN_TASKS_TABLE"]
    table = boto3.resource("dynamodb").Table(table_name)

    task_id = (
        (event or {}).get("humanTask", {}).get("Payload", {}).get("taskId")
        or (event or {}).get("humanTask", {}).get("taskId")
        or (event or {}).get("taskId")
    )
    if not task_id:
        return {"reviewStatus": "COMPLETED", "decision": "REJECTED", "reason": "Missing taskId"}

    resp = table.get_item(Key={"taskId": task_id})
    item = resp.get("Item") or {}
    status = item.get("status", "PENDING")

    if status == "PENDING":
        return {"reviewStatus": "PENDING", "taskId": task_id}
    return {
        "reviewStatus": "COMPLETED",
        "taskId": task_id,
        "decision": status,
        "humanNotes": item.get("humanNotes", ""),
    }

