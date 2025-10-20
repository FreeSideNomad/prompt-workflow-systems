#!/usr/bin/env python3
"""
Basic Self-Consistency example.

Demonstrates how to improve accuracy by generating
multiple reasoning paths and voting on answers.
"""

import sys
import os
import re
from typing import List, Tuple
from collections import Counter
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


class SelfConsistency:
    """Self-Consistency with Chain-of-Thought."""

    def __init__(self, num_samples: int = 5):
        """
        Initialize Self-Consistency solver.

        Args:
            num_samples: Number of reasoning paths
        """
        self.num_samples = num_samples
        self.client = create_client()

    def solve(self, problem: str) -> dict:
        """
        Solve problem using Self-Consistency.

        Args:
            problem: The problem to solve

        Returns:
            dict with answer, confidence, and paths
        """
        print(f"Generating {self.num_samples} "
              "independent solutions...")
        print("=" * 70)

        # Generate multiple reasoning paths
        reasoning_paths = []
        answers = []

        for i in range(self.num_samples):
            print(f"\nPath {i + 1}/{self.num_samples}:")
            path, answer = self._generate_path(problem)
            reasoning_paths.append(path)
            answers.append(answer)
            print(f"  Answer: {answer}")

        # Majority vote
        final_answer, confidence, distribution = (
            self._majority_vote(answers)
        )

        return {
            'answer': final_answer,
            'confidence': confidence,
            'distribution': distribution,
            'reasoning_paths': reasoning_paths,
            'all_answers': answers
        }

    def _generate_path(
        self, problem: str
    ) -> Tuple[str, str]:
        """Generate single Chain-of-Thought path."""
        prompt = f"""Solve this problem step-by-step:

{problem}

Let's think through this carefully:
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,  # Diversity for voting
            max_tokens=1024
        )

        # Extract answer
        answer = self._extract_answer(response)
        return response, answer

    def _extract_answer(self, reasoning: str) -> str:
        """Extract final answer from reasoning."""
        # Look for common answer indicators
        lines = reasoning.split('\n')

        for line in reversed(lines):
            line_lower = line.lower()
            if any(
                keyword in line_lower
                for keyword in [
                    'answer:',
                    'therefore',
                    'final answer',
                    'result:'
                ]
            ):
                # Extract the answer part
                for sep in [':', 'is', 'equals', '=']:
                    if sep in line:
                        answer = line.split(sep)[-1]
                        return self._normalize_answer(
                            answer.strip()
                        )

        # Fallback: last non-empty line
        for line in reversed(lines):
            if line.strip():
                return self._normalize_answer(
                    line.strip()
                )

        return "No answer found"

    def _normalize_answer(self, answer: str) -> str:
        """Normalize answer for comparison."""
        # Remove common punctuation
        answer = answer.strip(' .?,!;')

        # Extract numeric answers
        numbers = re.findall(r'-?\d+\.?\d*', answer)
        if numbers:
            # Return first number found
            return numbers[0]

        # Return lowercase for text answers
        return answer.lower()

    def _majority_vote(
        self, answers: List[str]
    ) -> Tuple[str, float, dict]:
        """Perform majority voting on answers."""
        # Count frequency of each answer
        counter = Counter(answers)

        # Get most common answer
        most_common = counter.most_common(1)[0]
        majority_answer = most_common[0]
        count = most_common[1]

        # Calculate confidence
        confidence = count / len(answers)

        # Distribution
        distribution = dict(counter)

        return majority_answer, confidence, distribution


def main():
    """Run Self-Consistency example."""

    problem = """A bakery made 48 cupcakes. They sold
3/4 of them in the morning. Then they made 12 more
cupcakes. How many cupcakes do they have now?"""

    print("=" * 70)
    print("SELF-CONSISTENCY EXAMPLE")
    print("=" * 70)
    print(f"\nProblem: {problem}\n")

    sc = SelfConsistency(num_samples=5)
    result = sc.solve(problem)

    print("\n" + "=" * 70)
    print("VOTING RESULTS")
    print("=" * 70)

    print(f"\nFinal Answer: {result['answer']}")
    print(f"Confidence: {result['confidence']:.0%}")

    print("\nVote Distribution:")
    for answer, count in result['distribution'].items():
        pct = (count / len(result['all_answers'])) * 100
        marker = "✓" if answer == result['answer'] else " "
        total = len(result['all_answers'])
        print(f"  {marker} {answer}: {count}/{total} "
              f"({pct:.0f}%)")

    print("\n" + "=" * 70)
    print("SAMPLE REASONING PATHS")
    print("=" * 70)

    # Show first 2 paths
    for i in range(min(2, len(result['reasoning_paths']))):
        print(f"\n--- Path {i + 1} ---")
        path = result['reasoning_paths'][i]
        # Show first 300 chars
        if len(path) > 300:
            print(path[:300] + "...")
        else:
            print(path)
        print(f"Answer: {result['all_answers'][i]}")


if __name__ == "__main__":
    main()
