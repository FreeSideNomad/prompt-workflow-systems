#!/usr/bin/env python3
"""
Executor role example.

Demonstrates executor agent that follows plans precisely
and produces high-quality work.
"""

import sys
import os
from typing import Optional, Dict, Any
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


EXECUTOR_ROLE = """You are a meticulous executor.

Your job is to:
- Follow plans precisely
- Produce high-quality work
- Use available tools effectively
- Report any blockers or ambiguities

You focus on execution, not strategy. If a plan is
unclear, ask for clarification."""


def execute_plan(
    plan: str,
    context: str = "",
    system_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Execute a plan and produce results.

    Args:
        plan: The plan to execute (numbered steps)
        context: Additional context or constraints
        system_prompt: Optional override for the executor
                      role

    Returns:
        Dictionary with execution results and metadata

    Example:
        >>> plan = '''1. Research topic
        ...           2. Create outline
        ...           3. Write draft'''
        >>> result = execute_plan(plan)
        >>> print(result['output'])
    """
    client = create_client()
    system = system_prompt or EXECUTOR_ROLE

    prompt_parts = [f"Execute this plan:\n\n{plan}"]

    if context:
        prompt_parts.append(f"\nAdditional context: {context}")

    prompt_parts.append("\nProvide the execution results:")
    prompt = "\n".join(prompt_parts)

    response = client.complete(
        prompt=prompt,
        system=system,
        temperature=0.5,
        max_tokens=2048,
    )

    return {"output": response, "plan": plan, "context": context}


def main():
    """Run example executor tasks."""

    print("=" * 60)
    print("EXECUTOR ROLE EXAMPLE")
    print("=" * 60)

    # Example: Execute a research plan
    research_plan = """1. Search for recent papers on
prompt engineering
2. Identify key themes and patterns
3. Summarize findings in bullet points
4. Note any gaps or limitations"""

    result = execute_plan(
        plan=research_plan, context="Focus on papers from 2024"
    )

    print("\nPlan:")
    print("-" * 60)
    print(result["plan"])

    print("\n\nContext:")
    print("-" * 60)
    print(result["context"])

    print("\n\nExecution Results:")
    print("-" * 60)
    print(result["output"])


if __name__ == "__main__":
    main()
