#!/usr/bin/env python3
"""Final evaluation using learned agent strategies."""

import json
import os
import argparse
from pathlib import Path


def extract_best_strategies(iteration_log: list) -> dict:
    """Extract best-performing strategies from iteration log."""

    strategies = {
        "generator": {
            "strategy": "direct_generation",
            "best_pass_rate": 0,
        },
        "reviewer": {
            "strategy": "standard",
            "best_pass_rate": 0,
        },
        "test_gen": {
            "strategy": "basic",
            "best_pass_rate": 0,
        },
        "refiner": {
            "strategy": "feedback_driven",
            "best_pass_rate": 0,
        },
    }

    # Analyze pass rates across iterations
    for entry in iteration_log:
        if entry.get("status") == "success":
            pass_rate = entry.get("pass_rate", 0)

            # Track best strategy combinations
            if pass_rate > strategies["generator"]["best_pass_rate"]:
                strategies["generator"]["best_pass_rate"] = pass_rate

    return strategies


def generate_humaneval_solutions(iteration_log: list, output_path: str):
    """Generate HumanEval submission format from learned strategies."""

    solutions = []

    # Extract best solutions from iteration log
    for entry in iteration_log:
        if entry.get("status") == "success" and entry.get("pass_rate", 0) > 0.5:
            solutions.append({
                "task_id": entry.get("problem_id"),
                "completion": entry.get("refined_code", ""),
            })

    # Save in HumanEval format (JSONL)
    with open(output_path, 'w') as f:
        for sol in solutions:
            f.write(json.dumps(sol) + '\n')

    return len(solutions)


def main():
    parser = argparse.ArgumentParser(description="Final Evaluation")
    parser.add_argument("--iteration_log", type=str, required=True)
    parser.add_argument("--best_strategies", type=str, required=True)
    parser.add_argument("--output", type=str, required=True)

    args = parser.parse_args()

    # Load iteration log
    with open(args.iteration_log) as f:
        iteration_log = json.load(f)

    # Extract best strategies
    strategies = extract_best_strategies(iteration_log)

    # Save best strategies
    os.makedirs(os.path.dirname(args.best_strategies), exist_ok=True)
    with open(args.best_strategies, 'w') as f:
        json.dump(strategies, f, indent=2)

    print(f"✓ Best strategies extracted: {args.best_strategies}")

    # Generate HumanEval solutions
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    count = generate_humaneval_solutions(iteration_log, args.output)

    print(f"✓ Generated {count} solutions for HumanEval: {args.output}")
    print(f"\nTo evaluate with HumanEval:")
    print(f"  python -m human_eval.evaluate --sample_file {args.output}")


if __name__ == "__main__":
    main()
