# CLARA - Credit Loan Analysis & Review Agent
[![DeepSource](https://app.deepsource.com/gh/navneet-singh2907/pixelrag-langchain.svg/?label=code+coverage&show_trend=true&token=IxW1QBGxZ_fS27YFYgJ81_u6)](https://app.deepsource.com/gh/navneet-singh2907/pixelrag-langchain/)
[![CI](https://github.com/navneet-singh2907/CLARA/actions/workflows/ci.yml/badge.svg)](https://github.com/navneet-singh2907/CLARA/actions/workflows/ci.yml)


CLARA is a LangChain + LangGraph product for reviewing small business loan applications with specialist agents, human-in-the-loop audit controls, rigorous evaluation, and exportable review packets.

**Public demo:** [CLARA on Vercel](https://clara-web-beta.vercel.app/)

**Live AWS Bedrock video:** [Watch the end-to-end demo]()
<!-- Add the final video URL inside the parentheses above. -->

## Portfolio Summary

This project treats agentic AI as a high-stakes financial decision-support workflow rather than a simple automation demo. A LangGraph orchestrator coordinates specialist agents for term extraction, compliance review, and credit risk scoring. The system then surfaces contradictions, generates counterfactual explanations, supports reviewer policy modes, logs human overrides, exports a PDF review packet, and evaluates performance against a 100-case synthetic gold suite that includes the original 50 Week 4 cases.

Default mode is deterministic so evaluation is reproducible. Live LangChain-backed LLM mode is the differentiator for the Agentic AI demo: it can route agents and judge models through Amazon Bedrock using IAM or through an OpenAI-compatible provider such as Nebius, displays live per-case progress for long evaluation runs, and can emit LangSmith traces for observability.

## AWS Bedrock Deployment Proof

The full CLARA application is deployed as a Docker workload on AWS Elastic Beanstalk. FastAPI, LangGraph orchestration, the five-agent workflow, and the Next.js interface run together on Elastic Beanstalk, while model calls use Claude Haiku 4.5 through Amazon Bedrock and the EC2 instance profile. This AWS path does not require an Anthropic API key.

**1. Elastic Beanstalk environment healthy and running the Bedrock release**

![AWS Elastic Beanstalk environment showing CLARA health as Ok and the Bedrock release running](docs/assets/aws-bedrock/clara-elastic-beanstalk-deployment.png)

**2. Runtime readiness confirms Bedrock, live agents, judges, and drift checks**

![CLARA readiness response showing the Bedrock provider and live model features available](docs/assets/aws-bedrock/clara-bedrock-readiness.png)

**3. Complete five-agent LangGraph execution**

<p align="center">
  <img src="docs/assets/aws-bedrock/clara-bedrock-agent-timeline.png" alt="CLARA five-agent LangGraph timeline completing successfully" width="560">
</p>

**4. Final review packet produced by the live AWS workflow**

![CLARA loan review completing at 100 percent with an escalation decision and high-risk rating](docs/assets/aws-bedrock/clara-bedrock-review-summary.png)

**5. Generated PDF submitted to two independent judges**

![CLARA uploaded packet judge workflow completing at 100 percent](docs/assets/aws-bedrock/clara-bedrock-packet-judge-progress.png)

**6. Primary and secondary judge results**

![CLARA primary and secondary judge scores showing 100 percent exact agreement](docs/assets/aws-bedrock/clara-bedrock-judge-scores.png)

## Why It Matters

Loan review decisions can affect whether a small business receives capital, survives a cash crunch, or expands hiring. That makes correctness, explainability, and auditability central engineering requirements. This project emphasizes evaluation and governance: ablations, judge agreement, confidence calibration, drift detection, contradiction handling, counterfactuals, and human override logs.

## Highlights

- LangGraph fan-out/fan-in orchestration with parallel specialist review
- Full-stack AWS Elastic Beanstalk deployment with Claude on Amazon Bedrock through IAM
- Agents for term extraction, compliance checking, and credit risk scoring
- Reviewer policy mode for SBA reviewer, bank underwriter, and CDFI lender postures
- Contradiction detection between compliance and credit-risk outputs
- Counterfactual explanations for remediable loan review issues
- Human override audit log per finding
- PDF export of the review packet
- LangSmith-compatible optional tracing
- 50-case Week 4 evaluation with clean, ambiguous, adversarial, edge-case, and known-failure tiers
- Ablation visualization, LLM-as-judge scaffold, inter-rater agreement, live LLM drift probing, deterministic drift benchmarking, and confidence calibration
- Per-case progress indicators for full live evaluation and judge runs
- FastAPI SSE streaming endpoints for live agent and evaluation events
- MCP evidence server for external agent/tool inspection of cases, policies, gold labels, and traces
- API rate limiting on live/repeated model endpoints to protect hosted demo credits
- GitHub Actions CI for lint, compile, and tests

## Results Snapshot

Current deterministic product benchmark on the original controlled SBA-style gold set:

| Metric | Result |
| --- | ---: |
| Gold set size | 30 cases |
| Difficulty tiers | 10 clean / 10 ambiguous / 10 adversarial |
| Final outcome accuracy | 100.00% |
| Risk band accuracy | 100.00% |
| Deterministic drift stability | 100.00% across 5 runs per case |
| Risk confidence expected calibration error | 17.00% |
| Test suite | CI-covered pytest suite |

The deterministic benchmark is intentionally controlled: it validates orchestration, scoring contracts, ablations, and UI behavior against a stable product-demo set. The Week 4 live evaluation expands this into a 50-case improvement lab where non-deterministic agent behavior, primary/secondary judge disagreement, failure attribution, and LangSmith traceability become visible. Confidence calibration remains visible as a separate quality signal even when label accuracy is high.

## Week 4 Evaluation Lab

Week 4 extends CLARA from a 30-case product demo into an evaluation-driven agent improvement lab. The controlled test set now contains 50 SBA-style cases split across clean, ambiguous, adversarial, edge-case, and known-failure scenarios.

Evaluation framing:

> I measure final loan-decision accuracy, compliance red-flag detection, risk-band calibration, agent trajectory correctness, judge agreement, drift stability, and p95 latency on CLARA, a multi-agent small business loan review pipeline, using a frozen 50-case golden dataset covering clean, ambiguous, edge, known-failure, and adversarial loan scenarios. I use exact-match and code-based evaluators for structured labels, LLM-as-judge for faithfulness and explainability, and primary-vs-secondary judge agreement for evaluator reliability. Pass bar: >=90% final outcome accuracy, >=90% compliance accuracy, >=85% risk-band accuracy, 0 critical false approvals, 100% trace coverage for live runs, and p95 latency low enough for demo review. I run this in LangSmith and report the measured delta from baseline to post-improvement.

LangSmith evidence:

- Dataset version: `clara-week4-v1`
- Dataset: `ec7896af-7117-4f7e-8972-0dc37239036a`
- Project: `CLARA Week 4 Eval Lab`

Baseline live run:

| Metric | Result |
| --- | ---: |
| Final outcome accuracy | 98.00% |
| Compliance accuracy | 98.00% |
| Risk band accuracy | 98.00% |
| Failures | 3 |

Targeted improvement run:

| Metric | Result |
| --- | ---: |
| Final outcome accuracy | 100.00% |
| Compliance accuracy | 100.00% |
| Risk band accuracy | 100.00% |
| Failures | 0 |
| Regressions | 0 |

The Week 4 evaluation does not just report a score. It identifies which agent failed, applies one targeted calibration fix, re-runs the same dataset, and documents the before/after delta.

Start here for the complete submission packet: [Week 4 Submission Packet](docs/week4_submission_packet.md).

## Reliability And Safety Hardening

CLARA includes production-style controls for live agent demos:

- LLM calls use a 30-second timeout and structured error context with agent, case, operation, provider, model, temperature, and a sanitized response preview.
- SSE streams preserve structured failure details and emit explicit `agent_failed` events when a specialist agent fails.
- Uploaded PDF/text loan documents are size-limited and validated before review.
- Missing required loan fields return clear `400` responses instead of silently creating weak default cases.
- If a critical specialist agent fails, CLARA produces a conservative fallback review packet and escalates to human review instead of collapsing the graph.

## MCP Evidence Server

CLARA includes a read-only MCP server so an external agent or MCP client can inspect the same evidence the app uses. This makes Week 4 evaluation more than a UI demo: another tool can ask CLARA for the source case, reviewer policy profile, expected gold label, deterministic pipeline comparison, and execution trace.

Run the MCP server locally:

```powershell
python -m loan_pipeline.mcp.evidence_server
```

Exposed MCP tools:

- `list_loan_cases` - list product-demo or Week 4 cases, optionally filtered by tier
- `lookup_loan_case` - return the structured source data for one loan case
- `get_policy_profile` - inspect SBA, bank, or CDFI reviewer thresholds
- `get_gold_label` - return the expected gold-set outcome for a case
- `compare_case_to_gold` - run CLARA deterministically and compare output to the gold label
- `inspect_pipeline_trace` - return agent trace entries, validation errors, agent errors, and review packet

This server is intentionally read-only. It does not mutate audit logs, spend live LLM credits, or write files. Its purpose is evidence retrieval, failure inspection, and reproducible evaluation support.

## Data Scope

The checked-in data is a curated SBA-style seed set, not a full production SBA corpus. It is designed for reproducible evaluation and contains clean, ambiguous, adversarial, edge-case, and known-failure cases with hand-authored labels. The project includes a public SBA FOIA loader scaffold in `loan_pipeline/data/load_sba_public.py`; expanding the gold set from downloaded SBA Open Data exports is the strongest v2 improvement.

## Architecture Diagram

```mermaid
flowchart LR
    A["Loan Case"] --> B["Term Extractor Agent"]
    B --> C["Schema Validator"]
    C --> D["Compliance Checker Agent"]
    C --> E["Credit Risk Scorer Agent"]
    D --> F["Review Synthesizer"]
    E --> F
    F --> G["Contradiction Detection"]
    F --> H["Counterfactual Explanations"]
    F --> I["Human Override Audit Log"]
    F --> J["PDF Review Packet"]
    F --> K["Evaluation Harness"]
    K --> L["Gold Set Metrics"]
    K --> M["Ablation"]
    K --> N["Judge Agreement"]
    K --> O["Drift + Calibration"]
```

## Architecture

The pipeline uses a hybrid LangGraph DAG:

1. Term Extractor Agent extracts structured loan-review fields.
2. Schema Validator checks completeness and state quality.
3. Compliance Checker Agent and Credit Risk Scorer Agent run as parallel specialist reviewers.
4. Compliance Checker evaluates documentation and policy concerns.
5. Credit Risk Scorer assigns risk band, rationale, and confidence.
6. Orchestrator resolves contradictions and prepares a human review packet.
7. Counterfactual explainer generates actionable "what would change the outcome" guidance.
8. Human reviewer can override individual findings with an audit rationale.
9. PDF packet exporter creates a portable review artifact for the human decision record.
10. Evaluation Harness scores the system against both the product-demo benchmark and the Week 4 50-case gold set.

The current orchestrator is backed by a compiled LangGraph `StateGraph`.

## Evaluation Standard

The evaluation harness is a first-class subsystem.

Product-demo gold set:

- 10 clean loan cases
- 10 ambiguous loan cases
- 10 adversarial loan cases

Week 4 evaluation set:

- 10 clean cases
- 10 ambiguous cases
- 15 adversarial cases
- 10 edge cases
- 5 known-failure cases

Evaluation includes:

- Agent-level metrics
- End-to-end pipeline metrics
- Ablation study
- LLM-as-judge scoring
- Second judge model agreement
- Manual spot-checking
- Failure analysis by category
- Agent contradiction detection for human adjudication
- Counterfactual explanations for escalated or failed reviews
- Human override audit log per finding
- PDF export of the human review packet
- Ablation visualization that shows each agent's measured contribution
- Confidence calibration comparing risk confidence to observed accuracy
- Live LLM drift probe for selected-case nondeterminism
- Deterministic drift benchmark for repeated benchmark reproducibility
- LangGraph execution trace showing the parallel specialist review stage
- Reviewer policy mode: SBA reviewer, bank underwriter, and CDFI lender

## Project Structure

```text
loan_pipeline/
  api/
    app.py
    streaming.py
    rate_limit.py
  agents/
    term_extractor.py
    compliance_checker.py
    credit_risk_scorer.py
  data/
    sba_loans.csv
    week4_sba_loans.csv
    load_sba_public.py
  graph/
    state.py
    orchestrator.py
    edges.py
  eval/
    gold_set.json
    week4_gold_set.json
    week4_dataset.py
    week4_evaluators.py
    week4_report.py
    week4_compare.py
    judge.py
    ablation.py
    drift.py
    calibration.py
    failure_attribution.py
  llm/
    client.py
    prompts.py
  review/
    contradictions.py
    counterfactuals.py
    audit.py
    pdf_export.py
    policies.py
  ui/
    app.py
  config.py
docs/
  architecture.md
  data_source.md
  demo_script.md
  evaluation_plan.md
  week4_submission_packet.md
  week4_submission.md
  week4_baseline_report.md
  week4_improvement_report.md
sample_documents/
  Northstar_Custom_Cabinets_Loan_Profile.pdf
scripts/
  week4_export_dataset.py
  week4_upload_dataset.py
  week4_run_baseline.py
  week4_compare_runs.py
web/
  app/
  package.json
requirements.txt
README.md
tests/
Dockerfile.api
docker-compose.yml
```

## Useful Docs

- [Architecture](docs/architecture.md)
- [System Architecture Diagrams](docs/system_architecture.md)
- [Evaluation Plan](docs/evaluation_plan.md)
- [Week 4 Submission Packet](docs/week4_submission_packet.md)
- [Week 4 Submission](docs/week4_submission.md)
- [Week 4 Baseline Report](docs/week4_baseline_report.md)
- [Week 4 Improvement Report](docs/week4_improvement_report.md)
- [Data Source Notes](docs/data_source.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Demo Script](docs/demo_script.md)
- [Demo Assets Checklist](docs/demo_assets.md)
- [ADV-007 Case Study](docs/case_study_adv_007.md)
- [CV And Interview Notes](docs/cv_bullets.md)
- [Sample Loan Documents](sample_documents/README.md)

## Demo Paths

Recommended recording path:

```powershell
docker compose up
```

Then open:

```text
http://localhost:3000
```

Alternative local development path:

```powershell
.\.venv\Scripts\python.exe -m uvicorn loan_pipeline.api.app:app --host 127.0.0.1 --port 8000 --reload
cd web
npm.cmd run dev
```

See [docs/demo_script.md](docs/demo_script.md) for the polished walkthrough and [DEPLOYMENT.md](DEPLOYMENT.md) for local, Docker, Vercel, and hosted-backend setup.

## Public Demo Safety

CLARA rate-limits expensive public API routes so a shared demo link cannot burn through model credits.

Open routes:

- `/health`
- `/readiness`
- `/cases`

Limited routes:

- `/review/stream`
- `/review/pdf`
- `/review/document`
- `/evaluation`
- `/evaluation/stream`
- `/ablation`
- `/drift/live/stream`
- `/judge-agreement`
- `/judge-agreement/stream`
- `/judge-agreement/packet`
- `/report`
- `/report/pdf`

Useful environment variables:

```text
RATE_LIMIT_WINDOW_SECONDS=3600
RATE_LIMIT_REVIEW_REQUESTS=10
RATE_LIMIT_UPLOAD_REQUESTS=5
RATE_LIMIT_EXPENSIVE_REQUESTS=3
CLARA_DEMO_KEY=<optional_private_demo_bypass_key>
```

When `CLARA_DEMO_KEY` is set, requests with header `x-clara-demo-key: <key>` bypass the public quota for recording or judging demos. Never put this key in frontend code.

## Setup

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install pinned dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copy environment variables:

```powershell
Copy-Item .env.example .env
```

Live LLM agent demo mode:

```text
USE_LLM_AGENTS=true
LLM_PROVIDER=nebius
NEBIUS_API_KEY=your_nebius_key
NEBIUS_BASE_URL=https://api.tokenfactory.nebius.com/v1/
OPENAI_MODEL=Qwen/Qwen3-235B-A22B-Instruct-2507
LLM_TEMPERATURE=0.2
PRIMARY_JUDGE_MODEL=Qwen/Qwen3-235B-A22B-Instruct-2507
SECONDARY_JUDGE_MODEL=openai/gpt-oss-120b
JUDGE_TEMPERATURE=0.2
```

The default deterministic mode keeps evaluation reproducible. For a live Agentic AI demo, set `USE_LLM_AGENTS=true` with `NEBIUS_API_KEY` and `NEBIUS_BASE_URL`. The project uses LangChain's OpenAI-compatible chat client, so Nebius model endpoints work by passing the Nebius base URL. In live mode, the Term Extractor, Compliance Checker reviewer note, and Credit Risk Scorer rationale use model calls. If `PRIMARY_JUDGE_MODEL` and `SECONDARY_JUDGE_MODEL` are set, the evaluation judge and inter-rater agreement flow use live model judges too. Set `LLM_TEMPERATURE` and `JUDGE_TEMPERATURE` above `0` when you want to demonstrate non-deterministic language behavior. The Drift tab has two modes: a selected-case live LLM drift probe for true repeated model calls, and a 30-case deterministic benchmark for reproducible baseline stability.

Optional LangSmith tracing:

```text
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key
LANGSMITH_PROJECT=loan-review-pipeline
```

Tracing is optional and off by default. When enabled, the pipeline emits LangSmith traces for the top-level loan review run, Term Extractor, Compliance Checker, Credit Risk Scorer, and Review Synthesizer. Deterministic mode remains reproducible while still giving an observable graph execution record.

Run the legacy Streamlit app:

```powershell
streamlit run loan_pipeline/ui/app.py
```

The Streamlit dashboard remains available as a local fallback. The primary demo UI is the Next.js app in `web/`.

Run the Next.js UI:

```powershell
cd web
npm.cmd install
$env:NEXT_PUBLIC_API_BASE_URL="http://127.0.0.1:8000"
npm.cmd run dev
```

Run the Dockerized full stack:

```powershell
Copy-Item .env.docker.example .env
docker compose up --build
```

Then open:

```text
http://localhost:3000
```

Run the optional SSE API:

```powershell
uvicorn loan_pipeline.api.app:app --reload --port 8000
```

Useful streaming endpoints:

```text
GET http://127.0.0.1:8000/health
GET http://127.0.0.1:8000/cases
GET http://127.0.0.1:8000/review/stream?case_id=ADV-001&policy=sba_reviewer
GET http://127.0.0.1:8000/evaluation/stream
GET http://127.0.0.1:8000/drift/live/stream?case_id=ADV-001&policy=sba_reviewer&repeats=3
GET http://127.0.0.1:8000/judge-agreement/stream
```

The SSE API emits events such as `run_started`, `agent_completed`, `drift_activity`, `drift_run_completed`, `progress`, `run_completed`, and `error`. This is intended for production-style observability and demoing that the agents are actively moving through the graph.

## Demo Script

See [docs/demo_script.md](docs/demo_script.md) for the polished presentation walkthrough.

See [DEPLOYMENT.md](DEPLOYMENT.md) for local, Vercel, and backend-host deployment setup.

Quick start:

```powershell
.\.venv\Scripts\python.exe -m uvicorn loan_pipeline.api.app:app --host 127.0.0.1 --port 8000 --reload
cd web
npm.cmd run dev
```

## Cupcake MVP

The first vertical slice uses SBA-style sample cases, rules-first agents, and a compiled LangGraph workflow:

- `CLEAN-001`: straightforward low-risk case
- `AMB-001`: ambiguous case with missing owner credit report
- `ADV-001`: adversarial case with prior default and missing documents

Run tests:

```powershell
pytest
```

Run the original product-demo evaluation:

```powershell
python -m loan_pipeline.eval.run_eval
```

The evaluation output includes metric accuracy, failure categories, and local judge-dimension averages.

Run the ablation study:

```powershell
python -m loan_pipeline.eval.ablation
```

Run the inter-rater agreement scaffold:

```powershell
python -m loan_pipeline.eval.inter_rater
```

Generate the Markdown evaluation report:

```powershell
python -m loan_pipeline.eval.report
```

Run the expanded 100-case deterministic evaluation from the repository root:

```powershell
.\.venv\Scripts\python.exe -m scripts.run_gold_eval --output output/gold100-pipeline.json
```

The dashboard's **Evaluation** tab uses the same suite. It combines the original
50 Week 4 cases with 50 new synthetic cases labeled for risk, compliance,
escalation and outcome. The added cases share neutral guarantee and term values
and retain the previously frozen risk labels. Their expected decisions are
synthetic judgments rather than observed lending outcomes. To compare the two
risk classifiers across all 100, set `TYPESAFE_API_KEY` locally and run:

```powershell
.\.venv\Scripts\python.exe -m scripts.run_jev_eval --dataset gold100 --live --model jev-1.14.0 --output output/gold100-risk.json
```

The dashboard's **Judge Agreement** tab also uses the 100-case suite. Its
results show how many cases received both judge scores. The historical Week 4
scripts, LangSmith dataset, and Week 4 live evaluation stream use the original
50 cases. Run the historical Week 4 workflow:

```powershell
.\.venv\Scripts\python.exe scripts\week4_export_dataset.py
.\.venv\Scripts\python.exe scripts\week4_upload_dataset.py
.\.venv\Scripts\python.exe scripts\week4_run_baseline.py --live --log-langsmith
.\.venv\Scripts\python.exe scripts\week4_compare_runs.py
.\.venv\Scripts\python.exe scripts\week4_langsmith_dashboard.py
```

The final command creates a LangSmith project named `CLARA Week 4 Baseline vs Improved`
and logs the baseline and improved artifacts as comparable summary runs against the same
50-case dataset. This gives reviewers a direct before/after experiment dashboard instead
of only separate traces.

## Limitations And Next Steps

- Default mode uses deterministic agent internals for reproducible evaluation; optional LLM mode is available through `USE_LLM_AGENTS=true`.
- Reviewer policy modes are configurable institutional postures, not official legal determinations.
- The included gold sets are SBA-style seed data; the public SBA FOIA loader is scaffolded for larger hand-adjudicated datasets.
- Next production steps would be FastAPI service packaging, durable checkpointing for long-running human review, and richer document parsing for scanned loan packets.

Normalize a downloaded SBA FOIA CSV in code:

```python
from pathlib import Path
from loan_pipeline.data.load_sba_public import load_sba_public_cases

cases = load_sba_public_cases(Path("loan_pipeline/data/foia_7a_2020_present.downloaded.csv"))
```

## SDLC Status

- Step 1: Problem Statement complete
- Step 2: Architecture Design complete
- Step 3: Environment & Hygiene complete
- Step 4: Cupcake MVP complete
- Step 5: Peer Review Iteration complete
- Step 6: Edge-Case Stress Testing complete
- Step 7: Ship Early Demo complete
- Step 8: Iteration Flywheel in progress
