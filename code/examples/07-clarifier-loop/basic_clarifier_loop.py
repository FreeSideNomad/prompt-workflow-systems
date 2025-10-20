#!/usr/bin/env python3
"""
Basic Clarifier-Loop example.

Demonstrates iterative refinement using a
generator-evaluator feedback loop.
"""

import sys
import os
from typing import Dict, Tuple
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


class ClarifierLoop:
    """Simple Clarifier-Loop implementation."""

    def __init__(
        self,
        quality_criteria: Dict[str, str],
        approval_threshold: float = 8.0,
        max_iterations: int = 3
    ):
        """
        Initialize Clarifier-Loop.

        Args:
            quality_criteria: Dict of criterion ->
                              description
            approval_threshold: Score needed (0-10)
            max_iterations: Max refinement rounds
        """
        self.criteria = quality_criteria
        self.threshold = approval_threshold
        self.max_iterations = max_iterations
        self.client = create_client()

    def generate_and_refine(self, task: str) -> dict:
        """
        Generate and iteratively refine output.

        Args:
            task: The task to complete

        Returns:
            dict with final output and metadata
        """
        print(f"Starting Clarifier-Loop "
              f"(max {self.max_iterations} iterations)")
        print("=" * 70)

        drafts = []

        for iteration in range(1, self.max_iterations + 1):
            print(f"\n--- Iteration {iteration} ---")

            # Generate or revise
            if iteration == 1:
                content = self._generate_initial(task)
            else:
                content = self._revise(
                    task,
                    drafts[-1]['content'],
                    drafts[-1]['feedback']
                )

            # Evaluate
            approved, score, feedback = (
                self._evaluate(content, task)
            )

            drafts.append({
                'content': content,
                'score': score,
                'feedback': feedback,
                'approved': approved
            })

            print(f"\nScore: {score:.1f}/10")
            print(f"Approved: {approved}")
            if not approved:
                print(f"Feedback: {feedback}")

            if approved:
                return {
                    'final_output': content,
                    'iterations': iteration,
                    'drafts': drafts,
                    'approved': True,
                    'final_score': score
                }

        # Max iterations reached
        return {
            'final_output': drafts[-1]['content'],
            'iterations': self.max_iterations,
            'drafts': drafts,
            'approved': False,
            'final_score': drafts[-1]['score']
        }

    def _generate_initial(self, task: str) -> str:
        """Generate initial draft."""
        print("Generating initial draft...")

        criteria_text = "\n".join([
            f"- {k}: {v}"
            for k, v in self.criteria.items()
        ])

        prompt = f"""Task: {task}

Quality Criteria:
{criteria_text}

Generate output that meets these criteria:
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=1024
        )

        return response

    def _revise(
        self,
        task: str,
        previous_draft: str,
        feedback: str
    ) -> str:
        """Revise draft based on feedback."""
        print("Revising based on feedback...")

        prompt = f"""Task: {task}

Previous Draft:
{previous_draft}

Feedback from Evaluator:
{feedback}

Revise the draft to address all feedback points.
Improve where needed but keep what works well:
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=1024
        )

        return response

    def _evaluate(
        self, content: str, task: str
    ) -> Tuple[bool, float, str]:
        """Evaluate content quality."""
        print("Evaluating draft...")

        criteria_text = "\n".join([
            f"- {k}: {v}"
            for k, v in self.criteria.items()
        ])

        prompt = f"""Evaluate this output for: {task}

Output:
{content}

Quality Criteria:
{criteria_text}

Provide:
1. SCORE: Rate 0-10 overall quality
2. ASSESSMENT: For each criterion, state if
   met (✓) or not (✗)
3. FEEDBACK: Specific improvements needed
   (or "Excellent work" if approved)

Approval threshold: {self.threshold}/10

Format:
SCORE: [number]
ASSESSMENT:
- [criterion 1]: ✓/✗ [note]
- [criterion 2]: ✓/✗ [note]
FEEDBACK: [specific improvements or approval]
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.0,
            max_tokens=512
        )

        # Parse evaluation
        score = 0.0
        approved = False
        feedback = ""

        for line in response.split('\n'):
            line = line.strip()

            if line.startswith("SCORE:"):
                try:
                    score_part = line.split(':')[1].strip()
                    score = float(
                        score_part.split()[0]
                    )
                except:
                    score = 0.0

            elif line.startswith("FEEDBACK:"):
                feedback = line.replace(
                    "FEEDBACK:", ""
                ).strip()

        # Auto-approve if score meets threshold
        if score >= self.threshold:
            approved = True

        return approved, score, feedback or response[:200]


def main():
    """Run Clarifier-Loop example."""

    criteria = {
        "Clarity": "Clear and easy to understand",
        "Completeness": "Covers all key points",
        "Structure": "Well-organized with sections",
        "Conciseness": "No unnecessary verbosity"
    }

    task = """Write a brief explanation of what
recursion is in programming, suitable for
beginners."""

    print("=" * 70)
    print("CLARIFIER-LOOP EXAMPLE")
    print("=" * 70)
    print(f"\nTask: {task}\n")

    loop = ClarifierLoop(
        quality_criteria=criteria,
        approval_threshold=8.0,
        max_iterations=3
    )

    result = loop.generate_and_refine(task)

    print("\n" + "=" * 70)
    print("FINAL RESULT")
    print("=" * 70)
    print(f"Approved: {result['approved']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Final Score: {result['final_score']:.1f}/10")

    print("\n" + "=" * 70)
    print("FINAL OUTPUT")
    print("=" * 70)
    print(result['final_output'])

    print("\n" + "=" * 70)
    print("IMPROVEMENT PROGRESSION")
    print("=" * 70)
    for i, draft in enumerate(result['drafts'], 1):
        print(f"\nDraft {i}: Score {draft['score']:.1f}/10")
        if not draft['approved']:
            print(f"Feedback: {draft['feedback']}")


if __name__ == "__main__":
    main()
