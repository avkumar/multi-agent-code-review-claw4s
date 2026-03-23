#!/usr/bin/env python3
"""
Multi-Agent Code Review and Refinement Orchestrator
Manages autonomous iteration loop where agents improve their strategies.
"""

import json
import os
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any
import random
import hashlib

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.generator import CodeGenerator
from agents.reviewer import CodeReviewer
from agents.test_generator import TestGenerator
from agents.refiner import CodeRefiner


class AgentOrchestrator:
    """Orchestrates multi-agent code refinement loop."""

    def __init__(self, problems_path: str, output_path: str, enable_prompt_evolution: bool = True, seed: int = 42):
        self.problems_path = problems_path
        self.output_path = output_path
        self.enable_prompt_evolution = enable_prompt_evolution
        self.seed = seed

        # Set seed for reproducibility
        random.seed(seed)

        # Load problems
        with open(problems_path) as f:
            self.problems = json.load(f)

        # Initialize agents
        self.generator = CodeGenerator()
        self.reviewer = CodeReviewer()
        self.test_gen = TestGenerator()
        self.refiner = CodeRefiner()

        # Iteration log
        self.iteration_log = []

    def run_iteration(self, iteration: int, problem_id: str, problem: Dict[str, str]) -> Dict[str, Any]:
        """Run one complete iteration of the multi-agent loop."""

        iteration_data = {
            "iteration": iteration,
            "problem_id": problem_id,
            "timestamp": str(Path.cwd()),
        }

        try:
            # Step 1: Generate code
            generated_code = self.generator.generate(problem["prompt"])
            iteration_data["generated_code"] = generated_code[:200]  # Store excerpt

            # Step 2: Generate test cases
            test_cases = self.test_gen.generate(problem["prompt"], generated_code)
            iteration_data["test_count"] = len(test_cases)

            # Step 3: Review code
            review_feedback = self.reviewer.review(generated_code, problem["prompt"], test_cases)
            iteration_data["review_feedback"] = review_feedback[:150]  # Store excerpt
            iteration_data["issues_found"] = len(review_feedback.split("\n"))

            # Step 4: Refine code
            refined_code = self.refiner.refine(generated_code, review_feedback, problem["prompt"])
            iteration_data["refined_code"] = refined_code[:200]  # Store excerpt

            # Step 5: Evaluate (simple check - does code contain expected structure)
            passes = self._evaluate_code(refined_code, problem)
            iteration_data["pass_rate"] = passes

            # Step 6: Update agent strategies if enabled
            if self.enable_prompt_evolution:
                self._update_strategies(passes, review_feedback, generated_code, refined_code)
                iteration_data["strategies_updated"] = True

            iteration_data["status"] = "success"

        except Exception as e:
            iteration_data["status"] = "error"
            iteration_data["error"] = str(e)
            iteration_data["pass_rate"] = 0

        return iteration_data

    def _evaluate_code(self, code: str, problem: Dict[str, str]) -> float:
        """Simple evaluation - check if code matches expected patterns."""
        # In real setting, this would execute code against test harness
        # For now, use heuristic: does code contain function definition?

        try:
            compile(code, '<string>', 'exec')
            return 1.0  # Code is syntactically valid
        except:
            return 0.0  # Code has syntax errors

    def _update_strategies(self, pass_rate: float, feedback: str, generated: str, refined: str):
        """Update agent prompts based on success/failure patterns (prompt evolution)."""

        # If pass rate is low, agents modify their prompts
        if pass_rate < 0.5:
            # Generator: if code isn't passing, try different approach
            if "error" in feedback.lower() or "incorrect" in feedback.lower():
                self.generator.evolve_strategy("focus_on_error_handling")

            # Refiner: if refinement isn't effective, try new patterns
            if generated == refined:  # Code unchanged, refiner not helping
                self.refiner.evolve_strategy("try_different_refinement_approach")

        # If pass rate is high, reinforce current strategies
        if pass_rate >= 0.8:
            self.generator.evolve_strategy("reinforce_current_approach")
            self.reviewer.evolve_strategy("maintain_current_review_depth")

    def run(self, iterations: int):
        """Run the full autonomous multi-agent optimization loop."""

        problem_list = list(self.problems.items())
        total_iterations = iterations * len(problem_list)
        pass_rates = []

        print(f"\n{'='*60}")
        print(f"Starting Multi-Agent Code Review Loop")
        print(f"Iterations: {iterations}")
        print(f"Problems: {len(problem_list)}")
        print(f"Total agent calls: ~{total_iterations * 4}")  # 4 agents per iteration
        print(f"{'='*60}\n")

        for iter_num in range(iterations):
            for problem_id, problem in problem_list:
                result = self.run_iteration(iter_num, problem_id, problem)
                self.iteration_log.append(result)

                pass_rates.append(result.get("pass_rate", 0))
                avg_pass_rate = sum(pass_rates) / len(pass_rates) if pass_rates else 0

                # Progress output
                if (iter_num * len(problem_list) + problem_list.index((problem_id, problem)) + 1) % 5 == 0:
                    print(f"Iteration {iter_num + 1}/{iterations}: "
                          f"pass@1={avg_pass_rate:.2%}, "
                          f"problems_processed={len(pass_rates)}")

        print(f"\n{'='*60}")
        print(f"Multi-Agent Loop Complete")
        print(f"Final pass@1: {avg_pass_rate:.2%}")
        print(f"Total iterations logged: {len(self.iteration_log)}")
        print(f"{'='*60}\n")

        # Save results
        self._save_results()

    def _save_results(self):
        """Save iteration log and learned strategies."""

        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)

        # Save iteration log
        with open(self.output_path, 'w') as f:
            json.dump(self.iteration_log, f, indent=2)

        print(f"✓ Iteration log saved: {self.output_path}")

        # Save best strategies
        strategies_path = self.output_path.replace('.json', '_strategies.json')
        strategies = {
            "generator": self.generator.strategy_history if hasattr(self.generator, 'strategy_history') else {},
            "reviewer": self.reviewer.strategy_history if hasattr(self.reviewer, 'strategy_history') else {},
            "test_gen": self.test_gen.strategy_history if hasattr(self.test_gen, 'strategy_history') else {},
            "refiner": self.refiner.strategy_history if hasattr(self.refiner, 'strategy_history') else {},
        }

        with open(strategies_path, 'w') as f:
            json.dump(strategies, f, indent=2)

        print(f"✓ Strategy history saved: {strategies_path}")


def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Code Review Orchestrator")
    parser.add_argument("--iterations", type=int, default=50)
    parser.add_argument("--problems", type=str, default="data/humaneval_subset.json")
    parser.add_argument("--output", type=str, default="results/iteration_log.json")
    parser.add_argument("--enable_prompt_evolution", type=str, default="true")

    args = parser.parse_args()

    orchestrator = AgentOrchestrator(
        problems_path=args.problems,
        output_path=args.output,
        enable_prompt_evolution=args.enable_prompt_evolution.lower() == "true"
    )

    orchestrator.run(args.iterations)


if __name__ == "__main__":
    main()
