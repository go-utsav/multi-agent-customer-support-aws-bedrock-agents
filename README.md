# Multi-Agent Customer Support System (AWS SAM + Amazon Bedrock)

This project is a **practical reference implementation** for an agentic, multi-step customer support workflow using:

- **AWS Step Functions** to orchestrate a ReAct-style loop (Reason + Act)
- **AWS Lambda** for each “agent/tool” step
- **Amazon Bedrock** for model reasoning / response generation
- **DynamoDB** for safeguards (circuit breaker) and human-in-the-loop tasks

> Educational project: deploying these resources can incur AWS charges. Follow the cleanup steps.

## Prerequisites

- Python **3.10+** (recommended: 3.10–3.12 for best AWS Lambda compatibility; local dev can be newer)
- AWS CLI configured (`aws configure`)
- AWS SAM CLI installed
- Docker (for `sam local`), optional but recommended

## Quickstart (Windows PowerShell)

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Install AWS SAM CLI (if you don’t have it)

- Option A (recommended): install via AWS docs (Windows installer)
- Option B: `pipx` (advanced)

You can verify after install:

```powershell
sam --version
```

4. Build:

```powershell
sam build
```

5. Deploy (guided):

```powershell
sam deploy --guided
```

## What gets deployed

- **Two Step Functions state machines**
  - ReAct support orchestrator
  - Human-review workflow
- **Lambda functions** for parsing, action selection, tool calls, reasoning, response generation, confidence checks, and delivery
- **DynamoDB tables**
  - circuit breaker state
  - human review tasks

## Local testing

After `sam build`, you can invoke a Lambda locally:

```powershell
sam local invoke ParseUserRequestFunction --event events\parse_user_request.json
```

## Bedrock Agent session memory demo (Part 1)

Set environment variables and run:

```powershell
$env:AGENT_ID="your-agent-id"
$env:AGENT_ALIAS_ID="your-agent-alias-id"
python scripts\invoke_bedrock_agent_session.py
```

## Step Functions notes

- The ReAct workflow definition is in `statemachines/react_support.asl.json`.\n+- The human review workflow definition is in `statemachines/human_review.asl.json`.\n+- In AWS, you can start executions with the console, or via CLI.

## Cleanup (avoid charges)

If you deployed with SAM, delete the stack:

```powershell
aws cloudformation delete-stack --stack-name <your-stack-name>
```

Then verify it’s gone:

```powershell
aws cloudformation describe-stacks --stack-name <your-stack-name>
```
