from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import boto3


@dataclass(frozen=True)
class CircuitState:
    status: str  # CLOSED | OPEN | HALF_OPEN
    opened_until_epoch: int
    failures: int
    successes: int
    updated_at_epoch: int


def _table():
    table_name = os.environ["CIRCUIT_BREAKER_TABLE"]
    return boto3.resource("dynamodb").Table(table_name)


def _now_epoch() -> int:
    return int(time.time())


def get_state(service_name: str) -> CircuitState:
    resp = _table().get_item(Key={"serviceName": service_name})
    item = resp.get("Item") or {}
    return CircuitState(
        status=item.get("circuitStatus", "CLOSED"),
        opened_until_epoch=int(item.get("openedUntilEpoch", 0) or 0),
        failures=int(item.get("failures", 0) or 0),
        successes=int(item.get("successes", 0) or 0),
        updated_at_epoch=int(item.get("updatedAtEpoch", 0) or 0),
    )


def is_open(state: CircuitState) -> bool:
    if state.status != "OPEN":
        return False
    return _now_epoch() < state.opened_until_epoch


def allow_request(service_name: str) -> bool:
    """
    - CLOSED: allow
    - OPEN: deny until cooldown elapses
    - HALF_OPEN: allow (we’ll flip to CLOSED on success, OPEN on failure)
    """
    state = get_state(service_name)
    if state.status == "OPEN" and not is_open(state):
        # Cooldown ended -> HALF_OPEN
        set_status(service_name, "HALF_OPEN", opened_until_epoch=0)
        return True
    return not is_open(state)


def set_status(service_name: str, status: str, opened_until_epoch: int) -> None:
    _table().put_item(
        Item={
            "serviceName": service_name,
            "circuitStatus": status,
            "openedUntilEpoch": int(opened_until_epoch),
            "failures": 0,
            "successes": 0,
            "updatedAtEpoch": _now_epoch(),
            "updatedAtIso": datetime.now(timezone.utc).isoformat(),
        }
    )


def record_result(
    *,
    service_name: str,
    success: bool,
    open_threshold: float = 0.5,
    min_calls: int = 4,
    cooldown_seconds: int = 300,
) -> Dict[str, Any]:
    """
    Counter-based circuit breaker (deployable in DynamoDB).

    We keep simple counters per service and compute error rate as:
      failures / (failures + successes)
    If error rate exceeds threshold and enough calls have happened, OPEN for cooldown.
    """
    state = get_state(service_name)
    failures = state.failures + (0 if success else 1)
    successes = state.successes + (1 if success else 0)
    total = failures + successes
    error_rate = (failures / total) if total else 0.0

    # If HALF_OPEN and success -> close immediately
    if state.status == "HALF_OPEN" and success:
        set_status(service_name, "CLOSED", opened_until_epoch=0)
        return {"status": "CLOSED", "errorRate": 0.0, "total": 0}

    # If HALF_OPEN and failure -> open immediately
    if state.status == "HALF_OPEN" and not success:
        set_status(service_name, "OPEN", opened_until_epoch=_now_epoch() + cooldown_seconds)
        return {"status": "OPEN", "errorRate": 1.0, "total": 1}

    # For CLOSED: evaluate threshold
    new_status = state.status
    opened_until = state.opened_until_epoch
    if total >= min_calls and error_rate > open_threshold:
        new_status = "OPEN"
        opened_until = _now_epoch() + cooldown_seconds
        failures = 0
        successes = 0

    _table().put_item(
        Item={
            "serviceName": service_name,
            "circuitStatus": new_status,
            "openedUntilEpoch": int(opened_until),
            "failures": int(failures),
            "successes": int(successes),
            "updatedAtEpoch": _now_epoch(),
            "updatedAtIso": datetime.now(timezone.utc).isoformat(),
        }
    )
    return {"status": new_status, "errorRate": error_rate, "total": total}

