from __future__ import annotations

import os
import time
import uuid
from datetime import datetime, timezone

import boto3
from aws_lambda_powertools import Logger

logger = Logger()


def lambda_handler(event, context):  # noqa: ARG001
    """
    Create a human review task in DynamoDB.
    A real system could integrate with Amazon A2I, Jira, Zendesk, Slack, etc.
    """
    logger.info({"event": event})

    table_name = os.environ["HUMAN_TASKS_TABLE"]
    table = boto3.resource("dynamodb").Table(table_name)

    inp = (event or {}).get("input", event or {})
    task_id = str(uuid.uuid4())

    now_epoch = int(time.time())
    expires_at = now_epoch + 3600  # TTL 1 hour

    item = {
        "taskId": task_id,
        "createdAtEpoch": now_epoch,
        "createdAtIso": datetime.now(timezone.utc).isoformat(),
        "expiresAt": expires_at,
        "status": "PENDING",  # PENDING | APPROVED | REJECTED
        "payload": inp,
    }
    table.put_item(Item=item)

    return {
        "taskId": task_id,
        "reviewStatus": "PENDING",
        "waitTime": 10,
    }

