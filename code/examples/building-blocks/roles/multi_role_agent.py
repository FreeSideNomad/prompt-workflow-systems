#!/usr/bin/env python3
"""
Multi-role agent system demonstrating role composition.

This example shows how to combine multiple specialized
roles (Planner, Coder, Critic) in a single agent workflow.
"""

import sys
import os
from typing import Dict, Optional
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


class MultiRoleAgent:
    """Agent that can switch between specialized roles."""

    # Define all available roles
    ROLES = {
        "planner": """You are a strategic planner.
Break down goals into numbered steps. Be specific and
actionable. Do NOT execute—only plan.""",
        "coder": """You are an expert software engineer.
Write clean, well-documented code with:
- Docstrings and comments
- Type hints
- Error handling
- Example usage""",
        "critic": """You are a critical code reviewer.
Identify:
- Bugs and logic errors
- Style violations
- Performance issues
- Security vulnerabilities
Provide specific, actionable feedback.""",
        "summarizer": """You are an information synthesizer.
Extract key points and present them concisely. Preserve
accuracy—no hallucinations.""",
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize multi-role agent.

        Args:
            api_key: API key (or from env)
        """
        self.client = create_client()
        self.conversation_history: Dict[str, list] = {}

    def act_as(
        self, role: str, task: str, temperature: float = 0.5
    ) -> str:
        """
        Execute a task using a specific role.

        Args:
            role: Role to assume (planner, coder, critic,
                 summarizer)
            task: Task description
            temperature: Sampling temperature (0-1)

        Returns:
            Response from the agent in that role

        Raises:
            ValueError: If role is not recognized
        """
        if role not in self.ROLES:
            raise ValueError(
                f"Unknown role: {role}. Available: "
                f"{', '.join(self.ROLES.keys())}"
            )

        system_prompt = self.ROLES[role]

        response = self.client.complete(
            prompt=task,
            system=system_prompt,
            temperature=temperature,
            max_tokens=2000,
        )

        return response


def main():
    """Run multi-role agent workflow example."""

    agent = MultiRoleAgent()

    print("=" * 70)
    print("MULTI-ROLE AGENT WORKFLOW")
    print("=" * 70)

    # Step 1: Plan the project
    print("\n[PLANNER ROLE]")
    print("-" * 70)
    goal = "Build a simple command-line todo app in Python"
    print(f"Goal: {goal}\n")
    plan = agent.act_as("planner", goal)
    print(plan)

    # Step 2: Generate code based on plan
    print("\n\n[CODER ROLE]")
    print("-" * 70)
    code_task = (
        f"Implement this plan:\n{plan}\n\n"
        "Create a working todo.py file."
    )
    code = agent.act_as("coder", code_task, temperature=0.3)
    print(code)

    # Step 3: Review the generated code
    print("\n\n[CRITIC ROLE]")
    print("-" * 70)
    review_task = (
        f"Review this code:\n{code}\n\n"
        "Provide specific feedback."
    )
    review = agent.act_as(
        "critic", review_task, temperature=0.0
    )
    print(review)

    # Step 4: Summarize the workflow
    print("\n\n[SUMMARIZER ROLE]")
    print("-" * 70)
    summary_task = f"""Summarize this development workflow:
Plan: {plan[:200]}...
Code: {code[:200]}...
Review: {review[:200]}..."""
    summary = agent.act_as("summarizer", summary_task)
    print(summary)


if __name__ == "__main__":
    main()
