import json

import httpx
import pytest

from loan_pipeline.agents.term_extractor import extract_terms_deterministic
from loan_pipeline.config import WEEK4_SBA_LOANS_CSV, load_sba_demo_cases
from loan_pipeline.eval.gold_suite import (
    load_gold_suite,
    load_holdout_examples,
    load_week4_examples,
)
from scripts.run_jev_eval import (
    JEV_URL,
    classify_with_jev,
    main,
    scoring_inputs,
    summarize,
)


def test_jev_uses_only_synthetic_scoring_fields_and_reads_choice() -> None:
    terms = extract_terms_deterministic(load_sba_demo_cases(WEEK4_SBA_LOANS_CSV)[0])

    def handle(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert request.method == "POST"
        assert str(request.url) == JEV_URL
        assert set(payload["state"]) == {
            "borrower_credit_score", "years_in_business", "prior_default",
            "loan_amount_usd", "jobs_supported", "customer_contracts_missing",
        }
        assert set(payload["questions"]["risk_band"]["criteria"]) == {"low", "medium", "high"}
        return httpx.Response(
            200, json={"model": "jev-test", "answers": {"risk_band": {"choice": "medium"}}}
        )

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        assert classify_with_jev(client, terms, "jev-latest") == ("MEDIUM", "jev-test")


def test_jev_summary_counts_high_risk_predictions_in_lower_bands() -> None:
    assert summarize([("HIGH", "MEDIUM", 3.0), ("LOW", "LOW", 1.0)]) == {
        "cases": 2,
        "accuracy": 0.5,
        "high_risk_cases": 1,
        "missed_high_risk": 1,
        "p95_ms": 3.0,
    }


def test_holdout_contains_50_distinct_new_inputs_with_all_risk_bands() -> None:
    holdout = load_holdout_examples()
    original = load_sba_demo_cases(WEEK4_SBA_LOANS_CSV)
    original_inputs = {
        tuple(scoring_inputs(extract_terms_deterministic(case)).values()) for case in original
    }
    holdout_inputs = {
        tuple(scoring_inputs(extract_terms_deterministic(case)).values())
        for case, _ in holdout
    }

    assert len(holdout) == len(holdout_inputs) == 50
    assert {case.case_id for case, _ in holdout}.isdisjoint(case.case_id for case in original)
    assert holdout_inputs.isdisjoint(original_inputs)
    assert {label.expected_risk_band for _, label in holdout} == {"LOW", "MEDIUM", "HIGH"}


def test_gold_suite_retains_week4_and_covers_100_distinct_cases() -> None:
    examples = load_gold_suite()
    assert examples[:50] == load_week4_examples()
    assert len(examples) == len({case.case_id for case, _ in examples}) == 100
    assert all(case.case_id == label.case_id for case, label in examples)
    assert all(case.term_months > 0 and case.industry and case.naics_code for case, _ in examples[50:])
    assert {label.expected_compliance_status for _, label in examples[50:]} == {"PASS", "REVIEW", "FAIL"}
    assert all(label.expected_escalation == (label.expected_outcome == "ESCALATE") for _, label in examples[50:])


def test_holdout_cli_saves_labeled_predictions(
    monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    report_path = tmp_path / "holdout.json"
    monkeypatch.setattr(
        "sys.argv",
        ["run_jev_eval", "--dataset", "holdout", "--case", "HOLD-001", "--output", str(report_path)],
    )

    assert main() == 0
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["dataset"] == "holdout"
    assert report["rules"]["cases"] == 1
    prediction, = report["predictions"]
    assert prediction["case_id"] == "HOLD-001"
    assert prediction["expected"] == prediction["rules"] == "LOW"
