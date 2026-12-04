"""Compare Jev with CLARA's deterministic scorer on bundled synthetic cases."""

import argparse
import json
import math
import os
from pathlib import Path
from time import perf_counter
from typing import cast

import httpx

from loan_pipeline.agents.credit_risk_scorer import run_credit_risk_scorer_deterministic
from loan_pipeline.agents.term_extractor import extract_terms_deterministic
from loan_pipeline.eval.gold_suite import (
    load_gold_suite,
    load_holdout_examples,
    load_week4_examples,
)
from loan_pipeline.graph.state import ExtractedTerms, RiskBand

JEV_URL = "https://api.typesafe.ai/v1/systemone"
CRITERIA = {
    "low": "Few material credit concerns in the supplied facts.",
    "medium": "Meaningful concerns or missing information that warrant closer review.",
    "high": "Severe credit concerns or multiple material risk factors together.",
}


def scoring_inputs(terms: ExtractedTerms) -> dict[str, int | float | bool | None]:
    return {
        "borrower_credit_score": terms.borrower_credit_score,
        "years_in_business": terms.years_in_business,
        "prior_default": terms.prior_default,
        "loan_amount_usd": terms.loan_amount,
        "jobs_supported": terms.jobs_supported,
        "customer_contracts_missing": "customer_contracts" in terms.missing_documents,
    }


def classify_with_jev(
    client: httpx.Client, terms: ExtractedTerms, model: str
) -> tuple[RiskBand, str]:
    response = client.post(
        JEV_URL,
        json={
            "model": model,
            "state": scoring_inputs(terms),
            "questions": {
                "risk_band": {
                    "type": "choice",
                    "instructions": (
                        "Classify the credit risk in this synthetic small-business case. "
                        "Use the supplied facts only. Null means unknown."
                    ),
                    "criteria": CRITERIA,
                }
            },
        },
    )
    response.raise_for_status()
    payload = response.json()
    try:
        choice = payload["answers"]["risk_band"]["choice"]
        resolved_model = payload["model"]
    except (KeyError, TypeError) as exc:
        raise ValueError("Jev returned an invalid risk-band response.") from exc
    if not isinstance(choice, str) or choice not in CRITERIA or not isinstance(resolved_model, str):
        raise ValueError("Jev returned an invalid risk-band response.")
    return cast(RiskBand, choice.upper()), resolved_model


def summarize(results: list[tuple[RiskBand, RiskBand, float]]) -> dict[str, int | float]:
    count = len(results)
    latencies = sorted(duration for _, _, duration in results)
    return {
        "cases": count,
        "accuracy": round(sum(gold == actual for gold, actual, _ in results) / count, 4),
        "high_risk_cases": sum(gold == "HIGH" for gold, _, _ in results),
        "missed_high_risk": sum(gold == "HIGH" and actual != "HIGH" for gold, actual, _ in results),
        "p95_ms": round(latencies[math.ceil(count * 0.95) - 1], 3),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Send synthetic inputs to TypeSafe.")
    parser.add_argument("--case", action="append", help="Run one case ID. Repeat to select several.")
    parser.add_argument("--model", default="jev-latest", help="TypeSafe model ID to evaluate.")
    loaders = {"week4": load_week4_examples, "holdout": load_holdout_examples, "gold100": load_gold_suite}
    parser.add_argument("--dataset", choices=loaders, default="week4")
    parser.add_argument("--output", type=Path, help="Save metrics and per-case predictions to JSON.")
    args = parser.parse_args()

    cases = {case.case_id: (case, gold) for case, gold in loaders[args.dataset]()}
    case_ids = list(dict.fromkeys(args.case)) if args.case else list(cases)
    if not case_ids or any(case_id not in cases for case_id in case_ids):
        parser.error("Choose at least one labeled case in the selected dataset.")
    if args.output and args.output.exists():
        parser.error("The output file already exists. Choose a new path.")

    api_key = os.getenv("TYPESAFE_API_KEY", "").strip()
    if args.live and not api_key:
        parser.error("Set TYPESAFE_API_KEY in the local .env before using --live.")

    rules: list[tuple[RiskBand, RiskBand, float]] = []
    jev: list[tuple[RiskBand, RiskBand, float]] = []
    models: set[str] = set()
    predictions: list[dict[str, str | float]] = []
    with httpx.Client(timeout=20.0, headers={"Authorization": f"Bearer {api_key}"}) as client:
        for case_id in case_ids:
            case, gold = cases[case_id]
            expected = cast(RiskBand, gold.expected_risk_band)
            terms = extract_terms_deterministic(case)
            start = perf_counter()
            actual = run_credit_risk_scorer_deterministic(terms).band
            duration = (perf_counter() - start) * 1_000
            rules.append((expected, actual, duration))
            prediction: dict[str, str | float] = {
                "case_id": case_id, "tier": gold.tier, "expected": expected,
                "rules": actual, "rules_ms": duration,
            }
            predictions.append(prediction)
            if not args.live:
                continue
            try:
                start = perf_counter()
                actual, resolved_model = classify_with_jev(client, terms, args.model)
                duration = (perf_counter() - start) * 1_000
                jev.append((expected, actual, duration))
                prediction.update(jev=actual, jev_ms=duration, jev_model=resolved_model)
                models.add(resolved_model)
            except httpx.HTTPStatusError as exc:
                parser.exit(1, f"Jev request failed for {case_id} (HTTP {exc.response.status_code}).\n")
            except (httpx.RequestError, ValueError) as exc:
                parser.exit(1, f"Jev request failed for {case_id} ({type(exc).__name__}).\n")

    report: dict[str, object] = {"dataset": args.dataset, "rules": summarize(rules)}
    if jev:
        report["jev"] = summarize(jev)
        report["jev_models"] = sorted(models)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as output:
            json.dump({**report, "predictions": predictions}, output, indent=2)
            output.write("\n")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
