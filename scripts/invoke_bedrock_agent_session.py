from __future__ import annotations

import os

import boto3
from botocore.exceptions import ClientError


def _env(name: str) -> str:
    val = os.getenv(name)
    if not val:
        raise RuntimeError(f"Missing required env var: {name}")
    return val


# Initialize Bedrock Agent Runtime client
bedrock_agent_runtime = boto3.client("bedrock-agent-runtime")


def create_agent_session(agent_id: str, agent_alias_id: str) -> str | None:
    """Create a new session for the Bedrock Agent (session memory)."""
    try:
        response = bedrock_agent_runtime.create_session(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionConfiguration={"enableTrace": True},
        )
        return response["sessionId"]
    except ClientError as e:
        print(f"Error creating session: {e}")
        return None


def invoke_agent_with_memory(agent_id: str, agent_alias_id: str, session_id: str, user_input: str):
    """Invoke the agent with memory of previous interactions."""
    try:
        response = bedrock_agent_runtime.invoke_agent(
            agentId=agent_id,
            agentAliasId=agent_alias_id,
            sessionId=session_id,
            inputText=user_input,
        )

        # Process the streaming response
        for event in response["completion"]:
            if "chunk" in event and "bytes" in event["chunk"]:
                text = event["chunk"]["bytes"].decode("utf-8")
                print(text, end="")

        print()  # newline after stream
        return response
    except ClientError as e:
        print(f"Error invoking agent: {e}")
        return None


if __name__ == "__main__":
    agent_id = _env("AGENT_ID")
    agent_alias_id = _env("AGENT_ALIAS_ID")

    session_id = create_agent_session(agent_id, agent_alias_id)
    if not session_id:
        raise SystemExit(1)

    invoke_agent_with_memory(agent_id, agent_alias_id, session_id, "My internet connection is slow")
    invoke_agent_with_memory(agent_id, agent_alias_id, session_id, "What troubleshooting steps should I try?")

