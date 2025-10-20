#!/usr/bin/env python3
"""
Multi-interpretation agent for ambiguous tasks.

When a task has multiple valid interpretations, this
agent generates solutions for each interpretation and
lets the user choose.
"""

import sys
import os
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "../../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../../..", ".env")
)

from common import create_client


class MultiInterpretationAgent:
    """Generate outputs for multiple interpretations of
    ambiguous tasks."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize multi-interpretation agent.

        Args:
            api_key: API key (or from env)
        """
        self.client = create_client()

    def identify_interpretations(self, task: str) -> List[str]:
        """
        Identify possible interpretations of an ambiguous
        task.

        Args:
            task: Ambiguous task description

        Returns:
            List of interpretation descriptions
        """
        system = """You are an expert at identifying
ambiguity. Given a task, list all reasonable
interpretations.

Respond in JSON format:
{
  "interpretations": [
    "Interpretation 1 description",
    "Interpretation 2 description",
    ...
  ]
}"""

        prompt = f"""Analyze this task and identify all
reasonable interpretations:

Task: {task}

What are the different ways this could be understood?"""

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.5,
            max_tokens=1000,
        )

        # Parse JSON response
        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return data.get("interpretations", [])

    def generate_for_interpretation(
        self, task: str, interpretation: str
    ) -> str:
        """
        Generate solution for a specific interpretation.

        Args:
            task: Original task
            interpretation: Specific interpretation to use

        Returns:
            Generated solution
        """
        system = """You are a helpful assistant. Follow the
specific interpretation provided and generate a complete
solution."""

        prompt = f"""Task: {task}

Interpretation: {interpretation}

Generate a solution based on this specific
interpretation:"""

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.5,
            max_tokens=2000,
        )

        return response

    def process_ambiguous(
        self, task: str, max_interpretations: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Process ambiguous task by generating multiple
        interpretations.

        Args:
            task: Ambiguous task description
            max_interpretations: Maximum interpretations
                               to generate

        Returns:
            List of dicts with interpretation and solution

        Example:
            >>> agent = MultiInterpretationAgent()
            >>> results = agent.process_ambiguous(
            ...     "Sort the data"
            ... )
            >>> for i, result in enumerate(results, 1):
            ...     print(
            ...         f"Option {i}: "
            ...         f"{result['interpretation']}"
            ...     )
            ...     print(result['solution'])
        """
        print("=" * 70)
        print("MULTI-INTERPRETATION AGENT")
        print("=" * 70)
        print(f"\nTask: {task}")

        # Step 1: Identify interpretations
        print("\n[IDENTIFYING INTERPRETATIONS]")
        interpretations = self.identify_interpretations(task)

        # Limit to max_interpretations
        interpretations = interpretations[:max_interpretations]

        print(f"Found {len(interpretations)} interpretations:")
        for i, interp in enumerate(interpretations, 1):
            print(f"  {i}. {interp}")

        # Step 2: Generate solution for each interpretation
        results = []

        for i, interpretation in enumerate(interpretations, 1):
            print(
                f"\n[GENERATING SOLUTION "
                f"{i}/{len(interpretations)}]"
            )
            print(f"Interpretation: {interpretation}")

            solution = self.generate_for_interpretation(
                task, interpretation
            )

            results.append(
                {
                    "interpretation": interpretation,
                    "solution": solution,
                    "index": i,
                }
            )

        return results

    def format_results(
        self, results: List[Dict[str, Any]]
    ) -> str:
        """
        Format multiple interpretations for user review.

        Args:
            results: List of interpretation results

        Returns:
            Formatted string for display
        """
        lines = [
            "=" * 70,
            "MULTIPLE INTERPRETATIONS",
            "=" * 70,
            "",
        ]

        for result in results:
            lines.append(f"\n{'=' * 70}")
            lines.append(
                f"OPTION {result['index']}: "
                f"{result['interpretation']}"
            )
            lines.append("=" * 70)
            lines.append(result["solution"])
            lines.append("")

        return "\n".join(lines)


def main():
    """Run example multi-interpretation agent."""

    agent = MultiInterpretationAgent()

    # Example 1: Ambiguous data task
    print("=" * 70)
    print("EXAMPLE 1: Ambiguous Data Task")
    print("=" * 70)

    ambiguous_task1 = "Sort the data"

    results1 = agent.process_ambiguous(
        ambiguous_task1, max_interpretations=3
    )

    print("\n" + agent.format_results(results1))

    # Example 2: Ambiguous summary task
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Ambiguous Summary")
    print("=" * 70)

    ambiguous_task2 = "Summarize the findings"

    results2 = agent.process_ambiguous(
        ambiguous_task2, max_interpretations=2
    )

    for i, result in enumerate(results2, 1):
        print(f"\n--- Option {i} ---")
        print(f"Interpretation: {result['interpretation']}")
        print(f"Solution: {result['solution'][:200]}...")

    # Example 3: Let user choose
    print("\n\n" + "=" * 70)
    print("INTERACTIVE SELECTION")
    print("=" * 70)

    print("\nWhich interpretation best matches your intent?")
    for i, result in enumerate(results2, 1):
        print(f"  {i}. {result['interpretation']}")

    # In a real application, get user input here
    # choice = int(
    #     input(f"\nEnter choice (1-{len(results2)}): ")
    # )
    # selected = results2[choice - 1]
    # print(f"\nSelected:\n{selected['solution']}")


if __name__ == "__main__":
    main()
