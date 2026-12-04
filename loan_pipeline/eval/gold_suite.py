"""The expanded synthetic evaluation suite and its frozen Week 4 subset."""

import csv

from loan_pipeline.config import (
    PROJECT_ROOT,
    WEEK4_GOLD_SET_JSON,
    WEEK4_SBA_LOANS_CSV,
    load_sba_demo_cases,
)
from loan_pipeline.eval.metrics import GoldLabel
from loan_pipeline.eval.run_eval import load_gold_labels
from loan_pipeline.graph.state import LoanCase

HOLDOUT_CASES = PROJECT_ROOT / "data" / "jev_risk_holdout.csv"
HOLDOUT_LABELS = PROJECT_ROOT / "eval" / "holdout_review_labels.csv"


def load_week4_examples() -> list[tuple[LoanCase, GoldLabel]]:
    cases = {case.case_id: case for case in load_sba_demo_cases(WEEK4_SBA_LOANS_CSV)}
    return [(cases[label.case_id], label) for label in load_gold_labels(WEEK4_GOLD_SET_JSON)]


def load_holdout_examples() -> list[tuple[LoanCase, GoldLabel]]:
    with HOLDOUT_LABELS.open(encoding="utf-8", newline="") as fixture:
        review_labels = {}
        for row in csv.DictReader(fixture):
            case_id = row["case_id"]
            if case_id in review_labels:
                raise ValueError(f"Duplicate holdout label: {case_id}")
            review_labels[case_id] = row

    examples: list[tuple[LoanCase, GoldLabel]] = []
    with HOLDOUT_CASES.open(encoding="utf-8", newline="") as fixture:
        for row in csv.DictReader(fixture):
            case_id = row["case_id"]
            label = review_labels.pop(case_id, None)
            if label is None:
                raise ValueError(f"Missing holdout label or duplicate case: {case_id}")
            if row["prior_default"] not in {"0", "1"} or row["customer_contracts_missing"] not in {"0", "1"}:
                raise ValueError(f"Invalid binary scoring input: {case_id}")
            if (
                row["expected_risk_band"] not in {"LOW", "MEDIUM", "HIGH"}
                or label["expected_compliance_status"] not in {"PASS", "REVIEW", "FAIL"}
                or label["expected_escalation"] not in {"true", "false"}
                or label["expected_outcome"] not in {"APPROVE", "CONDITIONAL_REVIEW", "ESCALATE"}
            ):
                raise ValueError(f"Invalid holdout label: {case_id}")

            amount = float(row["loan_amount_usd"])
            loan_case = LoanCase(
                case_id=case_id,
                borrower_name=f"Synthetic Applicant {case_id}",
                industry="Management consulting",
                naics_code="541611",
                loan_amount=amount,
                sba_guaranteed_amount=round(amount * 0.75, 2),
                term_months=84,
                jobs_supported=int(row["jobs_supported"]),
                borrower_credit_score=int(row["credit_score"]) if row["credit_score"] else None,
                years_in_business=float(row["years_in_business"]) if row["years_in_business"] else None,
                prior_default=row["prior_default"] == "1",
                missing_documents=["customer_contracts"] if row["customer_contracts_missing"] == "1" else [],
                difficulty_tier="holdout",
            )
            gold = GoldLabel(
                case_id=case_id,
                tier=loan_case.difficulty_tier,
                expected_compliance_status=label["expected_compliance_status"],
                expected_risk_band=row["expected_risk_band"],
                expected_escalation=label["expected_escalation"] == "true",
                expected_outcome=label["expected_outcome"],
            )
            examples.append((loan_case, gold))
    if review_labels:
        raise ValueError("Holdout labels contain case IDs that are absent from the input fixture.")
    return examples


def load_gold_suite() -> list[tuple[LoanCase, GoldLabel]]:
    return load_week4_examples() + load_holdout_examples()


def load_gold_cases() -> list[LoanCase]:
    return [case for case, _ in load_gold_suite()]
