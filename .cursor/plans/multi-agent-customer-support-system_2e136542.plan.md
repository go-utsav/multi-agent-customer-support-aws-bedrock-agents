---
name: multi-agent-customer-support-system
overview: Build a deployable AWS SAM project that demonstrates a multi-agent customer support workflow using Bedrock, Step Functions (ReAct), safeguards (timeouts/circuit breaker), model coordination, human-in-the-loop review, and tool integrations, with clear docs and local test events.
todos:
  - id: batch-a
    content: "Batch A: requirements.txt + SAM/README scaffolding (smallest approval set)"
    status: completed
  - id: batch-b
    content: "Batch B: ReAct ASL + core Lambdas (parse, determine, tool stubs, reason, respond)"
    status: in_progress
  - id: batch-c
    content: "Batch C: Safeguards (timeouts + DynamoDB circuit breaker) and integrate into Bedrock calls"
    status: pending
  - id: batch-d
    content: "Batch D: Model coordinator Lambda and routing logic"
    status: pending
  - id: batch-e
    content: "Batch E: Human-in-the-loop state machine + human task Lambdas + DynamoDB table"
    status: pending
  - id: batch-f
    content: "Batch F: Bedrock Agent session-memory demo script"
    status: pending
  - id: batch-g
    content: "Batch G: Docs, local events, and cleanup instructions to minimize charges"
    status: pending
---

## Target architecture (maps to the assignment parts)

- **Part1_BedrockAgentMemory**: a small Python module/script that shows `bedrock-agent-runtime.create_session()` + `invoke_agent()` with streaming output, using env vars for `AGENT_ID`/`AGENT_ALIAS_ID`.
- **Part2_ReActOrchestrator**: Step Functions state machine that implements **Parse → DetermineAction → Act → Reason → Loop/Respond**. Each Task state calls a Lambda.
- **Part3_Safeguards**: shared utility wrapper used by Bedrock-invoking Lambdas:
  - timeouts (cross-platform, no `signal` dependency)
  - structured error handling
  - circuit breaker backed by DynamoDB (simple counters + OPEN/HALF_OPEN/CLOSED + reset time)
- **Part4_ModelCoordinator**: Lambda that routes requests to different Bedrock models (Titan for classification, Haiku for QA, Sonnet for generation/general).
- **Part5_HumanInTheLoop**: Step Functions workflow that creates a review task in DynamoDB, waits/polls for approval, then delivers response.
- **ToolIntegrations**: “external tool” Lambdas for `Troubleshooting`, `Billing`, `Escalate` (stubbed with realistic outputs) so the orchestrator can “act” without always calling an LLM.
```mermaid
flowchart TD
  userInput[UserInput] --> reactSFN[ReAct_StateMachine]
  reactSFN --> parse[ParseUserRequest_Lambda]
  parse --> decide[DetermineAction_Lambda]
  decide --> choice{ActionChoice}
  choice --> troubleshoot[TroubleshootingTool_Lambda]
  choice --> billing[BillingTool_Lambda]
  choice --> escalate[EscalateTool_Lambda]
  troubleshoot --> reason[ReasonAboutResults_Lambda]
  billing --> reason
  escalate --> reason
  reason --> more{NeedMoreActions}
  more --> decide
  more --> respond[GenerateResponse_Lambda]
  respond --> hitlGate{HighRiskOrLowConfidence}
  hitlGate -->|no| done[ReturnToCaller]
  hitlGate -->|yes| hitlSFN[HumanReview_StateMachine]
  hitlSFN --> createTask[CreateHumanTask_Lambda]
  createTask --> waitState[Wait]
  waitState --> check[CheckHumanReviewStatus_Lambda]
  check --> process[ProcessHumanFeedback_Lambda]
  process --> deliver[DeliverResponse_Lambda]
```


## Repo structure we will create

- [`C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\template.yaml`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\template.yaml): SAM template defining Lambdas, Step Functions, DynamoDB tables, IAM permissions.
- [`...\src\shared\`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\src\shared\): shared utils
  - `bedrock_client.py` (invoke helpers)
  - `circuit_breaker.py` (DynamoDB-backed state)
  - `schemas.py` (Pydantic event models)
- [`...\src\functions\`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\src\functions\): Lambda handlers
  - `parse_user_request/handler.py`
  - `determine_action/handler.py`
  - `tool_troubleshoot/handler.py`
  - `tool_billing/handler.py`
  - `tool_escalate/handler.py`
  - `reason_about_results/handler.py`
  - `generate_response/handler.py`
  - `model_coordinator/handler.py`
  - `evaluate_confidence/handler.py`
  - `create_human_task/handler.py`
  - `check_human_review_status/handler.py`
  - `process_human_feedback/handler.py`
  - `deliver_response/handler.py`
- [`...\statemachines\`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\statemachines\): ASL definitions
  - `react_support.asl.json`
  - `human_review.asl.json`
- [`...\scripts\`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\scripts\): helper scripts
  - `invoke_bedrock_agent_session.py` (Part 1 demo)
  - `seed_human_review.py` (mark tasks approved/rejected)
- [`...\events\`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\events\): sample JSON inputs for `sam local invoke`.
- [`...\README.md`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\README.md): step-by-step setup, deploy, run, cleanup.
- [`...\requirements.txt`](C:\Users\utsav\projects\aws\agentic-ai\multi-agent-customer-support-system\requirements.txt): Python deps for local + Lambda packaging.

## Implementation approach (approval batches)

- **Batch A (deps + scaffolding)**
  - Update `requirements.txt`
  - Add `README.md` skeleton and `template.yaml` skeleton
- **Batch B (ReAct workflow)**
  - Add `statemachines/react_support.asl.json`
  - Add minimal Lambda handlers for Parse/Determine/Tools/Reason/Response
- **Batch C (safeguards)**
  - Add DynamoDB-backed circuit breaker + integrate into Bedrock calls
  - Add safe timeout wrapper + conservative model params
- **Batch D (model coordination)**
  - Add coordinator Lambda + wire it into response generation
- **Batch E (human-in-the-loop)**
  - Add `statemachines/human_review.asl.json`
  - Add human task Lambdas + DynamoDB table
- **Batch F (Bedrock Agent memory demo)**
  - Add `scripts/invoke_bedrock_agent_session.py` + env var driven IDs
- **Batch G (docs + cleanup)**
  - Expand README with exact commands for Windows PowerShell, plus cleanup steps to avoid charges.

## Key practical notes (so your local Windows dev works)

- Avoid using `signal.SIGALRM` in code paths you’ll run locally on Windows; implement timeouts using `time.monotonic()` + request-level limits instead.
- The circuit breaker snippet in the prompt uses DynamoDB list concatenation that DynamoDB doesn’t support; we’ll implement a **counter-based** breaker (success/failure counts in a rolling window) that is actually deployable.

## Validation (lightweight)

- Provide sample `events/*.json` to run `sam local invoke` for each Lambda.
- Provide a simple happy-path flow: troubleshoot request → tool call → reasoning → response.