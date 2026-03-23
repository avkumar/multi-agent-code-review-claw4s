#!/usr/bin/env python3
"""Test Generation Agent - Creates test cases for code validation."""

import anthropic
import os


class TestGenerator:
    """Generates test cases for code validation."""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.strategy_history = []
        self.coverage_focus = "basic"  # basic, comprehensive, edge_cases

    def generate(self, problem: str, code: str) -> str:
        """
        Generate test cases for code.

        Args:
            problem: Problem statement
            code: Code to test

        Returns:
            Test cases as string
        """

        system_prompt = f"""You are an expert in test design. Generate test cases for the given problem.

Coverage focus: {self.coverage_focus}

Return test cases in this format:
assert function_name(input) == expected_output

Include:
1. Normal cases
2. Edge cases
3. Boundary conditions"""

        user_message = f"""Problem:
{problem}

Code (for reference):
{code}

Generate 3-5 test cases that would verify if the code solves the problem correctly."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=512,
                messages=[
                    {"role": "user", "content": user_message}
                ],
                system=system_prompt,
            )

            return message.content[0].text

        except Exception as e:
            print(f"Test Generator error: {e}")
            return "# Could not generate tests\npass"

    def evolve_strategy(self, new_strategy: str):
        """Evolve test generation strategy."""
        self.strategy_history.append(self.coverage_focus)

        if new_strategy == "comprehensive_coverage":
            self.coverage_focus = "comprehensive"
        elif new_strategy == "focus_on_edge_cases":
            self.coverage_focus = "edge_cases"

        return self.coverage_focus
