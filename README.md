# Multi-Agent Customer Support System (AWS SAM + Amazon Bedrock)

This project is a **practical reference implementation** for an agentic, multi-step customer support workflow using:

- **AWS Step Functions** to orchestrate a ReAct-style loop (Reason + Act)
- **AWS Lambda** for each “agent/tool” step
- **Amazon Bedrock** for model reasoning / response generation
- **DynamoDB** for safeguards (circuit breaker) and human-in-the-loop tasks

> Educational project: deploying these resources can incur AWS charges. Follow the cleanup steps.

## Prerequisites

- Python **3.10+**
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

3. Build:

```powershell
sam build
```

4. Deploy (guided):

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

## Cleanup (avoid charges)

If you deployed with SAM, delete the stack:

```powershell
aws cloudformation delete-stack --stack-name <your-stack-name>
```

Then verify it’s gone:

```powershell
aws cloudformation describe-stacks --stack-name <your-stack-name>
```
