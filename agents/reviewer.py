#!/usr/bin/env python3
"""Code Review Agent - Reviews and critiques generated code."""

import anthropic
import os


class CodeReviewer:
    """Reviews code and provides constructive feedback."""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.strategy_history = []
        self.current_depth = "standard"  # standard, deep, superficial

    def review(self, code: str, problem: str, test_cases: str = "") -> str:
        """
        Review code and provide feedback.

        Args:
            code: Python code to review
            problem: Original problem statement
            test_cases: Test cases for context

        Returns:
            Feedback as string
        """

        system_prompt = f"""You are an expert code reviewer. Review the provided code against the problem spec.

Review depth: {self.current_depth}

Focus on:
1. Correctness - does it solve the problem?
2. Edge cases - are they handled?
3. Efficiency - is it reasonably optimized?
4. Clarity - is it readable?

Be concise and actionable."""

        user_message = f"""Problem:
{problem}

Generated Code:
{code}

{f'Test Cases: {test_cases}' if test_cases else ''}

Provide a brief review (2-3 sentences) with specific issues if any."""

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
            print(f"Reviewer error: {e}")
            return "Could not review code."

    def evolve_strategy(self, new_strategy: str):
        """Evolve review strategy."""
        self.strategy_history.append(self.current_depth)

        if new_strategy == "deepen_review":
            self.current_depth = "deep"
        elif new_strategy == "focus_on_correctness":
            self.current_depth = "correctness_focused"
        elif new_strategy == "maintain_current_review_depth":
            pass

        return self.current_depth
