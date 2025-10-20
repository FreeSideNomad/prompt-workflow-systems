#!/usr/bin/env python3
"""
Planner role example.

Demonstrates strategic planning agent that breaks down
complex goals into concrete steps.
"""

import sys
import os
from typing import Optional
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


PLANNER_ROLE = """You are a strategic planner.

Your job is to:
- Break down complex goals into concrete steps
- Identify dependencies between steps
- Sequence tasks logically
- Specify what resources/information each step needs

You do NOT execute tasks—only create plans for others to
follow.

Format your plans as numbered steps with clear
descriptions."""


def create_plan(
    goal: str, system_prompt: Optional[str] = None
) -> str:
    """
    Create a structured plan for achieving a goal.

    Args:
        goal: The objective to achieve
        system_prompt: Optional override for the planner role

    Returns:
        A numbered plan with concrete steps

    Example:
        >>> goal = "Build a weather app"
        >>> plan = create_plan(goal)
        >>> print(plan)
        1. Define core features (forecast, location
           search, alerts)
        2. Design data model for weather data
        3. Set up API integration with weather service
        ...
    """
    client = create_client()
    system = system_prompt or PLANNER_ROLE
    prompt = (
        f"Goal: {goal}\n\n"
        "Create a detailed plan to achieve this goal:"
    )

    response = client.complete(
        prompt=prompt,
        system=system,
        temperature=0.3,  # Lower temp for focused planning
        max_tokens=2000,
    )

    return response


def main():
    """Run example planning tasks."""

    # Example 1: Simple planning task
    print("=" * 60)
    print("EXAMPLE 1: Workshop Planning")
    print("=" * 60)

    goal1 = "Organize a team workshop on prompt engineering"
    plan1 = create_plan(goal1)
    print(f"Goal: {goal1}")
    print("\nPlan:")
    print("-" * 60)
    print(plan1)

    # Example 2: Technical project planning
    print("\n\n" + "=" * 60)
    print("EXAMPLE 2: Technical Project")
    print("=" * 60)

    goal2 = (
        "Implement user authentication in a web application"
    )
    plan2 = create_plan(goal2)
    print(f"Goal: {goal2}")
    print("\nPlan:")
    print("-" * 60)
    print(plan2)


if __name__ == "__main__":
    main()
