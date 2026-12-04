"""Run CLARA's 100-case gold suite in deterministic mode."""

import argparse
import json
from pathlib import Path

from loan_pipeline.config import offline_evaluation_context
from loan_pipeline.eval.gold_suite import load_gold_suite
from loan_pipeline.eval.run_eval import run_eval


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the full JSON report to a new file.")
    args = parser.parse_args()

    if args.output and args.output.exists():
        parser.error("The output file already exists. Choose a new path.")

    with offline_evaluation_context():
        result = run_eval(examples=load_gold_suite(), include_details=True)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(result, output, indent=2)
            output.write("\n")
    print(json.dumps({key: result[key] for key in (
        "summary", "pipeline_p95_ms", "critical_false_approvals",
    )}, indent=2))


if __name__ == "__main__":
    main()
