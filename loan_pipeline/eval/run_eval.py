"""Run the loan review evaluation harness."""

import json
from math import ceil
from pathlib import Path
from time import perf_counter
from typing import Any, Callable

from loan_pipeline.config import GOLD_SET_JSON, load_sba_demo_cases
from loan_pipeline.eval.calibration import risk_calibration_points, summarize_confidence_calibration
from loan_pipeline.eval.judge import run_configured_primary_judge
from loan_pipeline.eval.metrics import GoldLabel, score_case, summarize_scores
from loan_pipeline.graph.orchestrator import run_pipeline
from loan_pipeline.graph.state import LoanCase

ProgressCallback = Callable[[int, int, str], None]


def run_eval(
    gold_path: Path = GOLD_SET_JSON,
    cases_path: Path | None = None,
    progress_callback: ProgressCallback | None = None,
    *,
    examples: list[tuple[LoanCase, GoldLabel]] | None = None,
    include_details: bool = False,
) -> dict[str, Any]:
    if examples is None:
        cases_source = load_sba_demo_cases(cases_path) if cases_path else load_sba_demo_cases()
        cases = {loan_case.case_id: loan_case for loan_case in cases_source}
        examples = [(cases[label.case_id], label) for label in load_gold_labels(gold_path)]
    total_cases = len(examples)

    scores = []
    judge_scores = []
    failures = []
    failure_counts: dict[str, int] = {}
    packets_by_case = {}
    case_results = []
    for index, (loan_case, label) in enumerate(examples, start=1):
        if progress_callback:
            progress_callback(index - 1, total_cases, label.case_id)
        start = perf_counter()
        packet = run_pipeline(loan_case)
        elapsed_ms = (perf_counter() - start) * 1_000
        packets_by_case[label.case_id] = packet
        score = score_case(loan_case, packet, label)
        scores.append(score)
        judge_scores.append(run_configured_primary_judge(loan_case, packet, label))
        if include_details:
            case_results.append(
                {
                    "case_id": label.case_id,
                    "tier": label.tier,
                    "term_extraction_correct": score.term_extraction_correct,
                    "expected_compliance": label.expected_compliance_status,
                    "compliance": packet.compliance.status,
                    "expected_risk": label.expected_risk_band,
                    "risk": packet.risk.band,
                    "expected_escalation": label.expected_escalation,
                    "escalation": packet.escalation_required,
                    "expected_outcome": label.expected_outcome,
                    "outcome": packet.recommended_outcome,
                    "pipeline_ms": elapsed_ms,
                }
            )

        if not all(
            [
                score.term_extraction_correct,
                score.compliance_correct,
                score.risk_correct,
                score.escalation_correct,
                score.outcome_correct,
            ]
        ):
            category = categorize_failure(score)
            failure_counts[category] = failure_counts.get(category, 0) + 1
            failures.append(
                {
                    "case_id": score.case_id,
                    "tier": score.tier,
                    "failure_category": category,
                    "term_extraction_correct": score.term_extraction_correct,
                    "compliance_correct": score.compliance_correct,
                    "risk_correct": score.risk_correct,
                    "escalation_correct": score.escalation_correct,
                    "outcome_correct": score.outcome_correct,
                }
            )

    if progress_callback:
        progress_callback(total_cases, total_cases, "complete")

    result = {
        "summary": summarize_scores(scores),
        "risk_confidence_calibration": summarize_confidence_calibration(
            risk_calibration_points(packets_by_case, scores)
        ),
        "local_judge_summary": summarize_judge_scores(judge_scores),
        "failure_counts": failure_counts,
        "failures": failures,
    }
    if include_details:
        timings = sorted(row["pipeline_ms"] for row in case_results)
        result["pipeline_p95_ms"] = round(timings[ceil(total_cases * 0.95) - 1], 3) if timings else 0.0
        result["critical_false_approvals"] = sum(
            row["expected_escalation"] and row["outcome"] == "APPROVE" for row in case_results
        )
        result["case_results"] = case_results
    return result


def load_gold_labels(path: Path = GOLD_SET_JSON) -> list[GoldLabel]:
    with path.open(encoding="utf-8") as gold_file:
        payload = json.load(gold_file)

    labels: list[GoldLabel] = []
    for tier, cases in payload["tiers"].items():
        for case in cases:
            labels.append(
                GoldLabel(
                    case_id=case["case_id"],
                    tier=tier,
                    expected_compliance_status=case["expected_compliance_status"],
                    expected_risk_band=case["expected_risk_band"],
                    expected_escalation=case["expected_escalation"],
                    expected_outcome=case["expected_outcome"],
                )
            )

    return labels


def categorize_failure(score) -> str:
    if not score.term_extraction_correct:
        return "Extraction Failure"
    if not score.compliance_correct:
        return "Compliance Failure"
    if not score.risk_correct:
        return "Risk Calibration Failure"
    if not score.escalation_correct or not score.outcome_correct:
        return "Orchestration Failure"
    return "Uncategorized Failure"


def summarize_judge_scores(judge_scores) -> dict[str, float]:
    if not judge_scores:
        return {}

    fields = [
        "faithfulness",
        "completeness",
        "risk_calibration",
        "compliance_accuracy",
        "explainability",
        "overall_score",
    ]
    return {
        field: round(sum(getattr(score, field) for score in judge_scores) / len(judge_scores), 4)
        for field in fields
    }


if __name__ == "__main__":
    print(json.dumps(run_eval(), indent=2))
