#!/usr/bin/env python3
"""
Basic Chain-of-Thought (CoT) example.

Demonstrates how to use CoT prompting for step-by-step
reasoning on a simple math problem.
"""

import sys
import os
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), "../..", ".env"))

from common import create_client


def solve_with_cot(problem: str) -> str:
    """
    Solve a problem using Chain-of-Thought prompting.

    Args:
        problem: The problem statement

    Returns:
        The solution with reasoning steps
    """
    client = create_client()

    prompt = f"""
Solve this problem step-by-step. Show your reasoning
clearly.

Problem: {problem}

Let's think through this step-by-step:
"""

    response = client.complete(
        prompt=prompt,
        temperature=0.0,  # Deterministic for math
        max_tokens=1024
    )

    return response


def main():
    """Run example CoT problems."""

    # Example 1: Simple arithmetic
    problem1 = """
    A restaurant had 23 customers for breakfast,
    19 for lunch, and 31 for dinner. How many
    customers did they serve in total?
    """

    print("=" * 60)
    print("EXAMPLE 1: Simple Arithmetic")
    print("=" * 60)
    print(f"Problem: {problem1.strip()}")
    print("\n" + "-" * 60)
    print("Solution with CoT:")
    print("-" * 60)

    solution1 = solve_with_cot(problem1)
    print(solution1)

    # Example 2: Multi-step reasoning
    problem2 = """
    If a train travels at 60 mph and needs to cover
    180 miles, how long will the journey take?
    """

    print("\n\n" + "=" * 60)
    print("EXAMPLE 2: Multi-step Reasoning")
    print("=" * 60)
    print(f"Problem: {problem2.strip()}")
    print("\n" + "-" * 60)
    print("Solution with CoT:")
    print("-" * 60)

    solution2 = solve_with_cot(problem2)
    print(solution2)


if __name__ == "__main__":
    main()
