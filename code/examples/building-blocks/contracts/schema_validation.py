#!/usr/bin/env python3
"""
Schema validation using Pydantic for type-safe agent
contracts.

Ensures agent outputs conform to expected structure and
constraints.
"""

import sys
import os
import json
from typing import List
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "../../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../../..", ".env")
)

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    ValidationError,
)
from common import create_client


class CodeReview(BaseModel):
    """Validated code review output with constraints."""

    summary: str = Field(..., min_length=10, max_length=500)
    bugs: List[str] = Field(default_factory=list)
    style_issues: List[str] = Field(default_factory=list)
    performance_issues: List[str] = Field(
        default_factory=list
    )
    security_issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    score: int = Field(..., ge=1, le=10)

    @field_validator("score")
    @classmethod
    def score_must_be_valid(cls, v):
        """Ensure score is in valid range."""
        if not 1 <= v <= 10:
            raise ValueError("Score must be between 1 and 10")
        return v

    @field_validator("summary")
    @classmethod
    def summary_not_empty(cls, v):
        """Ensure summary is meaningful."""
        if not v or v.strip() == "":
            raise ValueError("Summary cannot be empty")
        return v.strip()

    def has_critical_issues(self) -> bool:
        """Check if review found critical issues."""
        return (
            len(self.bugs) > 0 or len(self.security_issues) > 0
        )

    def get_issue_count(self) -> int:
        """Get total number of issues found."""
        return (
            len(self.bugs)
            + len(self.style_issues)
            + len(self.performance_issues)
            + len(self.security_issues)
        )


def review_code_validated(
    code: str, language: str
) -> CodeReview:
    """
    Review code with validated structured output.

    Args:
        code: Source code to review
        language: Programming language

    Returns:
        Validated CodeReview instance

    Raises:
        ValidationError: If output doesn't match schema

    Example:
        >>> code = "def add(a, b): return a + b"
        >>> review = review_code_validated(code, "Python")
        >>> print(
        ...     f"Critical: {review.has_critical_issues()}"
        ... )
        >>> print(f"Total: {review.get_issue_count()}")
    """
    client = create_client()

    system_prompt = f"""You are an expert {language}
code reviewer. Respond ONLY with valid JSON matching
this schema:
{{
  "summary": "string (10-500 chars)",
  "bugs": ["list of bugs"],
  "style_issues": ["list of style issues"],
  "performance_issues": ["list of performance issues"],
  "security_issues": ["list of security issues"],
  "suggestions": ["list of suggestions"],
  "score": integer 1-10
}}"""

    prompt = (
        f"Review this {language} code:\n\n"
        f"```{language}\n{code}\n```"
    )

    response = client.complete(
        prompt=prompt,
        system=system_prompt,
        temperature=0.0,
        max_tokens=2000,
    )

    response_text = response

    # Extract and parse JSON
    start = response_text.find("{")
    end = response_text.rfind("}") + 1
    json_str = response_text[start:end]
    raw_data = json.loads(json_str)

    # Validate with Pydantic
    # (raises ValidationError if invalid)
    validated = CodeReview(**raw_data)

    return validated


def main():
    """Run example with validated code review."""

    print("=" * 70)
    print("VALIDATED CODE REVIEW")
    print("=" * 70)

    # Example 1: Valid code
    good_code = """
def fibonacci(n: int) -> int:
    '''Calculate nth Fibonacci number.'''
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""

    try:
        print("\nReviewing good code...")
        review = review_code_validated(good_code, "Python")

        print("\nValidation successful!")
        print(f"  Summary: {review.summary}")
        print(f"  Score: {review.score}/10")
        print(
            f"  Critical issues: "
            f"{review.has_critical_issues()}"
        )
        print(
            f"  Total issues: {review.get_issue_count()}"
        )

        # Access validated fields
        if review.suggestions:
            print("\n  Suggestions:")
            for suggestion in review.suggestions:
                print(f"    - {suggestion}")

    except ValidationError as e:
        print(f"\nValidation failed: {e}")

    # Example 2: Problematic code
    print("\n" + "=" * 70)

    bad_code = """
def process_data(data):
    result = eval(data)
    return result
"""

    try:
        print("\nReviewing problematic code...")
        review = review_code_validated(bad_code, "Python")

        print("\nValidation successful!")
        print(f"  Score: {review.score}/10")
        print(
            f"  Critical issues: "
            f"{review.has_critical_issues()}"
        )

        if review.security_issues:
            print("\n  Security Issues:")
            for issue in review.security_issues:
                print(f"    - {issue}")

        if review.bugs:
            print("\n  Bugs:")
            for bug in review.bugs:
                print(f"    - {bug}")

    except ValidationError as e:
        print(f"\nValidation failed: {e}")


if __name__ == "__main__":
    main()
