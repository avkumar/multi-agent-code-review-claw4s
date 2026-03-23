#!/usr/bin/env python3
"""Code Refinement Agent - Improves code based on feedback."""

import anthropic
import os


class CodeRefiner:
    """Refines and improves code based on feedback."""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.strategy_history = []
        self.refinement_approach = "feedback_driven"  # feedback_driven, iterative, conservative

    def refine(self, code: str, feedback: str, problem: str) -> str:
        """
        Refine code based on feedback.

        Args:
            code: Original code
            feedback: Feedback from reviewer
            problem: Original problem statement

        Returns:
            Improved code as string
        """

        system_prompt = f"""You are an expert code refiner. Improve the provided code based on feedback.

Refinement approach: {self.refinement_approach}

Guidelines:
1. Address specific issues mentioned in feedback
2. Maintain code clarity
3. Don't over-engineer
4. Return complete, runnable code

Return only the refined code, no explanations."""

        user_message = f"""Problem:
{problem}

Original Code:
{code}

Feedback:
{feedback}

Provide improved code that addresses the feedback."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": user_message}
                ],
                system=system_prompt,
            )

            refined = message.content[0].text
            # Remove markdown if present
            refined = refined.replace("```python", "").replace("```", "")
            return refined.strip()

        except Exception as e:
            print(f"Refiner error: {e}")
            return code  # Return original if refinement fails

    def evolve_strategy(self, new_strategy: str):
        """Evolve refinement strategy."""
        self.strategy_history.append(self.refinement_approach)

        if new_strategy == "try_different_refinement_approach":
            self.refinement_approach = "iterative"
        elif new_strategy == "aggressive_improvement":
            self.refinement_approach = "aggressive"
        elif new_strategy == "maintain_conservative":
            self.refinement_approach = "conservative"

        return self.refinement_approach
