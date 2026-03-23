#!/usr/bin/env python3
"""Code Generation Agent - Generates Python code solutions."""

import anthropic
import os


class CodeGenerator:
    """Generates code solutions using Claude API."""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.strategy_history = []
        self.current_strategy = "direct_generation"

    def generate(self, problem_prompt: str, feedback: str = "") -> str:
        """
        Generate code solution for a problem.

        Args:
            problem_prompt: The problem statement/spec
            feedback: Optional feedback from previous iterations

        Returns:
            Python code as string
        """

        system_prompt = f"""You are an expert Python programmer. Your task is to write correct, efficient Python code.

Current strategy: {self.current_strategy}

Rules:
1. Write complete, runnable Python code
2. Include necessary imports
3. Handle edge cases
4. Return code only, no explanations

{f'Previous feedback: {feedback}' if feedback else ''}"""

        user_message = f"""Write Python code to solve this problem:

{problem_prompt}

Provide only the Python code, no markdown or explanations."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": user_message}
                ],
                system=system_prompt,
            )

            code = message.content[0].text
            # Remove markdown code blocks if present
            code = code.replace("```python", "").replace("```", "")
            return code.strip()

        except Exception as e:
            print(f"Generator error: {e}")
            return "# Error generating code\npass"

    def evolve_strategy(self, new_strategy: str):
        """Evolve the generation strategy based on results."""
        self.strategy_history.append(self.current_strategy)

        if new_strategy == "focus_on_error_handling":
            self.current_strategy = "error_handling_focus"
        elif new_strategy == "try_different_approach":
            self.current_strategy = "step_by_step_reasoning"
        elif new_strategy == "reinforce_current_approach":
            # Keep current strategy
            pass

        return self.current_strategy
