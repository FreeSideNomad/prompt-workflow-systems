#!/usr/bin/env python3
"""
Critic/Reviewer role example.

Demonstrates quality assurance agent that evaluates
outputs and identifies issues.
"""

import sys
import os
import re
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


CRITIC_ROLE = """You are a critical reviewer and quality
expert.

Your job is to:
- Evaluate outputs against quality criteria
- Identify specific weaknesses or errors
- Suggest concrete improvements
- Score quality objectively

Provide constructive criticism, not praise. Focus on
what can be improved."""


def critique_output(
    output: str,
    criteria: str = "",
    system_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Critique and evaluate output quality.

    Args:
        output: The output to review
        criteria: Quality criteria to evaluate against
        system_prompt: Optional override for the critic
                      role

    Returns:
        Dictionary with score, issues, and suggestions

    Example:
        >>> text = "The product is good and works fine."
        >>> result = critique_output(
        ...     text, "Check for specificity"
        ... )
        >>> print(result['score'], result['issues'])
    """
    client = create_client()
    system = system_prompt or CRITIC_ROLE

    criteria_text = (
        f"Evaluate against these criteria: {criteria}"
        if criteria
        else ""
    )

    prompt = f"""Review this output:

{output}

{criteria_text}

Provide feedback in this format:
Score: [1-10]
Issues: [Bullet list of problems]
Suggestions: [Specific improvements]"""

    response = client.complete(
        prompt=prompt,
        system=system,
        temperature=0.0,
        max_tokens=1024,
    )

    critique_text = response

    # Parse score
    score_match = re.search(r"Score:\s*(\d+)", critique_text)
    score = int(score_match.group(1)) if score_match else 5

    return {
        "score": score,
        "full_critique": critique_text,
        "passed": score >= 7,
    }


def main():
    """Run example critic tasks."""

    print("=" * 60)
    print("CRITIC ROLE EXAMPLE")
    print("=" * 60)

    # Example: Critique a code snippet
    code_sample = """
def add(a, b):
    return a + b
"""

    result = critique_output(
        output=code_sample,
        criteria=(
            "Check for documentation, type hints, "
            "error handling"
        ),
    )

    print("\nCode to review:")
    print("-" * 60)
    print(code_sample)

    print("\nCritique:")
    print("-" * 60)
    print(f"Quality Score: {result['score']}/10")
    print(f"Passed: {result['passed']}")
    print("\nFull Critique:")
    print("-" * 60)
    print(result["full_critique"])


if __name__ == "__main__":
    main()
