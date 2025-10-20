#!/usr/bin/env python3
"""
Structured output contracts using JSON and TypedDict.

Demonstrates how to define and enforce structured data
formats for agent inputs and outputs.
"""

import sys
import os
import json
from typing import TypedDict, List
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


# Define output contract using TypedDict
class CodeReviewOutput(TypedDict):
    """Contract for code review output."""

    summary: str
    bugs: List[str]
    style_issues: List[str]
    performance_issues: List[str]
    security_issues: List[str]
    suggestions: List[str]
    score: int


def review_code(code: str, language: str) -> CodeReviewOutput:
    """
    Review code with structured JSON output.

    Args:
        code: Source code to review
        language: Programming language
               (Python, JavaScript, etc.)

    Returns:
        Structured code review data

    Example:
        >>> code = "def add(a, b): return a + b"
        >>> review = review_code(code, "Python")
        >>> print(f"Score: {review['score']}/10")
        >>> print(f"Bugs: {len(review['bugs'])}")
    """
    client = create_client()

    system_prompt = f"""You are an expert {language}
code reviewer. Review code for bugs, style, performance,
and security issues.

CRITICAL: Respond ONLY with valid JSON in this exact
format:
{{
  "summary": "Overall assessment (1-2 sentences)",
  "bugs": ["List of bugs found"],
  "style_issues": ["List of style violations"],
  "performance_issues": ["List of performance concerns"],
  "security_issues": ["List of security vulnerabilities"],
  "suggestions": ["List of improvement suggestions"],
  "score": <number 1-10>
}}"""

    prompt = f"""Review this {language} code:

```{language}
{code}
```

Provide your review as JSON:"""

    response = client.complete(
        prompt=prompt,
        system=system_prompt,
        temperature=0.0,  # Deterministic for structured out
        max_tokens=2000,
    )

    response_text = response

    # Extract JSON from response
    try:
        # Find JSON in response
        # (handles markdown code blocks)
        start = response_text.find("{")
        end = response_text.rfind("}") + 1

        if start >= 0 and end > start:
            json_str = response_text[start:end]
            review_data = json.loads(json_str)
            return review_data
        else:
            raise ValueError("No JSON found in response")

    except (json.JSONDecodeError, ValueError) as e:
        print(f"Warning: Failed to parse JSON: {e}")
        # Return fallback structure
        return {
            "summary": "Review parsing failed",
            "bugs": [],
            "style_issues": [],
            "performance_issues": [],
            "security_issues": [],
            "suggestions": [response_text[:200]],
            "score": 0,
        }


def main():
    """Run example code review with structured output."""

    # Example 1: Review simple Python code
    python_code = """
def calculate_total(items):
    total = 0
    for item in items:
        total = total + item['price']
    return total
"""

    print("=" * 70)
    print("CODE REVIEW EXAMPLE")
    print("=" * 70)
    print(f"\nCode to review:\n{python_code}")

    review = review_code(python_code, "Python")

    print("\nReview Results:")
    print("-" * 70)
    print(f"  Summary: {review['summary']}")
    print(f"  Score: {review['score']}/10")

    if review["bugs"]:
        print(f"\n  Bugs ({len(review['bugs'])}):")
        for bug in review["bugs"]:
            print(f"    - {bug}")

    if review["style_issues"]:
        print(
            f"\n  Style Issues "
            f"({len(review['style_issues'])}):"
        )
        for issue in review["style_issues"]:
            print(f"    - {issue}")

    if review["suggestions"]:
        print(
            f"\n  Suggestions "
            f"({len(review['suggestions'])}):"
        )
        for suggestion in review["suggestions"]:
            print(f"    - {suggestion}")

    # Example 2: Review problematic code
    print("\n" + "=" * 70)
    print("REVIEW WITH ISSUES")
    print("=" * 70)

    bad_code = """
def login(username, password):
    query = "SELECT * FROM users WHERE name='" + username + "'"
    exec(query)
"""

    print(f"\nCode to review:\n{bad_code}")
    review2 = review_code(bad_code, "Python")

    print("\nReview Results:")
    print("-" * 70)
    print(f"  Security Issues: {review2['security_issues']}")
    print(f"  Score: {review2['score']}/10")


if __name__ == "__main__":
    main()
