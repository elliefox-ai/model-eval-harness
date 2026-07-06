#!/usr/bin/env python3
"""
Basic evaluation example — run a test set against configured models.

Usage:
    python examples/basic_eval.py --test-set reasoning --models gpt-4o,claude-sonnet

Make sure API keys are set:
    export OPENAI_API_KEY=sk-...
    export ANTHROPIC_API_KEY=sk-ant-...
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from eval_harness.config import MODELS
from eval_harness.test_cases import load_test_set
from eval_harness.models import query_model
from eval_harness.scorers import score_response
from eval_harness.report import generate_report


def main():
    parser = argparse.ArgumentParser(description="Run model evaluation")
    parser.add_argument(
        "--test-set", required=True,
        help="Name of test set file in test_sets/ (without .jsonl)"
    )
    parser.add_argument(
        "--models", default="",
        help="Comma-separated model names to run (default: all configured)"
    )
    parser.add_argument(
        "--output-dir", default="results",
        help="Directory for output reports"
    )
    args = parser.parse_args()

    # Load test cases
    test_path = Path(__file__).parent.parent / "test_sets" / f"{args.test_set}.jsonl"
    if not test_path.exists():
        print(f"Error: test set not found at {test_path}")
        sys.exit(1)

    cases = load_test_set(test_path)
    print(f"Loaded {len(cases)} test cases from {test_path.name}")

    # Select models
    if args.models:
        names = [n.strip() for n in args.models.split(",")]
        models = [m for m in MODELS if m.name in names]
    else:
        models = MODELS

    if not models:
        print("No models configured. Edit eval_harness/config.py to add models.")
        sys.exit(1)

    print(f"Evaluating {len(models)} models: {', '.join(m.name for m in models)}")
    print()

    # Run evaluation
    all_scores = []
    for case in cases:
        for model in models:
            print(f"  [{model.name}] {case.id}...", end=" ", flush=True)
            try:
                response = query_model(model, case.prompt)
                score = score_response(case, response, model.name)
                all_scores.append(score)
                status = "✓" if score.passed else "✗"
                print(f"{score.total_score}/{score.max_score} {status}")
            except Exception as e:
                print(f"ERROR: {e}")
                all_scores.append(Score(
                    test_id=case.id, model_name=model.name,
                    response=f"[ERROR: {e}]",
                    passed_contains=False, passed_not_contains=False,
                    passed_format=False, passed_length=False,
                    total_score=0.0,
                ))

    # Generate report
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    paths = generate_report(
        all_scores, args.test_set,
        output_dir=args.output_dir, timestamp=timestamp
    )
    print(f"\nReport saved:\n  {paths['markdown']}\n  {paths['html']}")


if __name__ == "__main__":
    main()
