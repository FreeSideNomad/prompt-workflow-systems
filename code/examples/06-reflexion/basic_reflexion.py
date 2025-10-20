#!/usr/bin/env python3
"""
Basic Reflexion example.

Demonstrates learning from failures through explicit
reflection and iterative improvement.
"""

import sys
import os
from typing import Callable, Tuple
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../..", ".env")
)

from common import create_client


class ReflexionAgent:
    """Simple Reflexion implementation."""

    def __init__(
        self,
        evaluator: Callable[[str], Tuple[bool, str]],
        max_attempts: int = 3
    ):
        """
        Initialize Reflexion agent.

        Args:
            evaluator: Function(output) -> (success,
                       feedback)
            max_attempts: Maximum retry attempts
        """
        self.evaluator = evaluator
        self.max_attempts = max_attempts
        self.client = create_client()
        self.reflections = []

    def solve(self, task: str) -> dict:
        """
        Solve task using Reflexion.

        Args:
            task: The task to complete

        Returns:
            dict with success, output, attempts
        """
        print(f"Starting Reflexion (max {self.max_attempts} "
              "attempts)")
        print("=" * 70)

        attempts = []

        for attempt_num in range(1, self.max_attempts + 1):
            print(f"\n--- Attempt {attempt_num} ---")

            # Execute attempt
            output = self._execute_attempt(
                task, attempt_num
            )

            # Evaluate
            success, feedback = self.evaluator(output)

            attempts.append({
                'output': output,
                'success': success,
                'feedback': feedback
            })

            status = "✓ Success" if success else "✗ Failure"
            print(f"\nEvaluation: {status}")
            print(f"Feedback: {feedback}")

            if success:
                return {
                    'success': True,
                    'output': output,
                    'attempts': attempt_num,
                    'reflections': self.reflections
                }

            # Reflect on failure
            if attempt_num < self.max_attempts:
                print("\n--- Reflecting on Failure ---")
                reflection = self._reflect(
                    task, output, feedback
                )
                self.reflections.append(reflection)
                print(f"Reflection: {reflection}")

        # Max attempts reached
        return {
            'success': False,
            'output': attempts[-1]['output'],
            'attempts': self.max_attempts,
            'reflections': self.reflections
        }

    def _execute_attempt(
        self, task: str, attempt_num: int
    ) -> str:
        """Execute one task attempt."""
        # Build prompt with past reflections
        prompt_parts = [f"Task: {task}\n"]

        if self.reflections:
            prompt_parts.append(
                "Previous attempts and reflections:\n"
            )
            for i, refl in enumerate(
                self.reflections, 1
            ):
                prompt_parts.append(
                    f"\nAttempt {i} Reflection: {refl}\n"
                )

            prompt_parts.append(
                f"Now make attempt {attempt_num}, "
                "applying these insights."
            )
        else:
            prompt_parts.append(
                "This is your first attempt."
            )

        prompt_parts.append(
            "\nSolve the task step by step. "
            "End with 'ANSWER: [your answer]'"
        )

        prompt = "\n".join(prompt_parts)

        response = self.client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=1024
        )

        return response

    def _reflect(
        self, task: str, output: str, feedback: str
    ) -> str:
        """Generate reflection on failure."""
        prompt = f"""Task: {task}

Your attempt failed with this output:
{output}

Evaluator Feedback: {feedback}

Analyze this failure:
1. What went wrong?
2. Why did this approach fail?
3. What strategy should be tried next?

Provide a brief reflection (2-3 sentences):
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=512
        )

        return response.strip()


def simple_evaluator(output: str) -> Tuple[bool, str]:
    """
    Simple evaluator for demonstration.

    Checks if output contains a riddle answer.
    """
    # Looking for "echo" as answer to riddle
    if "echo" in output.lower():
        return True, "Correct answer found!"
    else:
        return False, (
            "Answer incorrect or missing. "
            "Hint: Think about sound."
        )


def main():
    """Run Reflexion example."""

    task = """Solve this riddle: I speak without a mouth
and hear without ears. I have no body, but come alive
with wind. What am I?"""

    print("=" * 70)
    print("REFLEXION EXAMPLE")
    print("=" * 70)
    print(f"\nTask: {task}\n")

    agent = ReflexionAgent(
        evaluator=simple_evaluator,
        max_attempts=3
    )

    result = agent.solve(task)

    print("\n" + "=" * 70)
    print("FINAL RESULT")
    print("=" * 70)
    print(f"Success: {result['success']}")
    print(f"Attempts: {result['attempts']}")

    print("\n" + "=" * 70)
    print("LEARNING PROGRESSION")
    print("=" * 70)

    if result['reflections']:
        print("\nReflections accumulated:")
        for i, refl in enumerate(
            result['reflections'], 1
        ):
            print(f"\n{i}. {refl}")
    else:
        print("\nNo reflections needed - "
              "solved on first attempt!")

    print("\n" + "=" * 70)
    print("FINAL OUTPUT")
    print("=" * 70)
    print(result['output'])


if __name__ == "__main__":
    main()
