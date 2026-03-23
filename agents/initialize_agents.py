#!/usr/bin/env python3
"""Initialize agent prompt baselines."""

import os
import json

def initialize_agents():
    """Create baseline agent prompts."""

    agents_dir = os.path.dirname(__file__)
    prompts_dir = os.path.join(agents_dir, "prompts")
    os.makedirs(prompts_dir, exist_ok=True)

    # Generator baseline
    generator_prompt = """You are an expert Python programmer. Write correct, efficient code.
Rules:
1. Complete, runnable code
2. Include all necessary imports
3. Handle edge cases
4. Code only, no explanations"""

    # Reviewer baseline
    reviewer_prompt = """You are an expert code reviewer. Review code for correctness, efficiency, and clarity.
Provide concise, actionable feedback (2-3 sentences).
Focus on: Does it solve the problem? Are edge cases handled? Is it efficient?"""

    # Test Generator baseline
    test_gen_prompt = """You are an expert in test design. Generate comprehensive test cases.
Format: assert function_name(input) == expected_output
Include: normal cases, edge cases, boundary conditions"""

    # Refiner baseline
    refiner_prompt = """You are an expert code refiner. Improve code based on specific feedback.
Guidelines:
1. Address feedback issues directly
2. Maintain clarity
3. Return complete, runnable code
4. No over-engineering"""

    # Save prompts
    with open(os.path.join(prompts_dir, "generator_v1.txt"), "w") as f:
        f.write(generator_prompt)

    with open(os.path.join(prompts_dir, "reviewer_v1.txt"), "w") as f:
        f.write(reviewer_prompt)

    with open(os.path.join(prompts_dir, "test_generator_v1.txt"), "w") as f:
        f.write(test_gen_prompt)

    with open(os.path.join(prompts_dir, "refiner_v1.txt"), "w") as f:
        f.write(refiner_prompt)

    print("✓ 4 agents initialized with baseline prompts")
    print(f"  - Generator v1")
    print(f"  - Reviewer v1")
    print(f"  - Test Generator v1")
    print(f"  - Refiner v1")
    print(f"\nPrompts directory: {prompts_dir}")


if __name__ == "__main__":
    initialize_agents()
