#!/usr/bin/env python3
"""
Clarifier role example.

Demonstrates clarification specialist that identifies
unclear requirements and asks targeted questions.
"""

import sys
import os
import json
from typing import Optional, Dict, Any, List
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


CLARIFIER_ROLE = """You are a clarification specialist.

Your job is to:
- Identify ambiguous or unclear requirements
- Ask specific, targeted questions
- Ensure all necessary information is gathered
- Validate understanding before proceeding

Never assume. When in doubt, ask."""


def identify_ambiguities(
    request: str, system_prompt: Optional[str] = None
) -> Dict[str, Any]:
    """
    Identify unclear aspects and generate clarifying
    questions.

    Args:
        request: The request/requirement to analyze
        system_prompt: Optional override for the
                      clarifier role

    Returns:
        Dictionary with questions and analysis

    Example:
        >>> req = "Build a website"
        >>> result = identify_ambiguities(req)
        >>> print(result['questions'])
    """
    client = create_client()
    system = system_prompt or CLARIFIER_ROLE

    prompt = f"""Analyze this request for ambiguities:

"{request}"

Identify what needs clarification. Respond in JSON
format:
{{
  "has_ambiguities": true/false,
  "questions": ["question1", "question2", ...]
}}

Be specific about what information is missing."""

    response = client.complete(
        prompt=prompt,
        system=system,
        temperature=0.3,
        max_tokens=1024,
    )

    text = response

    # Parse JSON response
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])
    except (json.JSONDecodeError, ValueError):
        data = {
            "has_ambiguities": True,
            "questions": ["Could not parse response"],
        }

    return {
        "has_ambiguities": data.get("has_ambiguities", False),
        "questions": data.get("questions", []),
        "raw_response": text,
    }


def main():
    """Run example clarifier tasks."""

    print("=" * 60)
    print("CLARIFIER ROLE EXAMPLE")
    print("=" * 60)

    # Example 1: Vague request
    print("\nExample 1: Vague Request")
    print("-" * 60)

    vague_request = "Create a function to process data"
    print(f"Request: {vague_request}")

    result = identify_ambiguities(vague_request)

    if result["has_ambiguities"]:
        print("\nAmbiguities detected!")
        print("\nQuestions to clarify:")
        for i, q in enumerate(result["questions"], 1):
            print(f"  {i}. {q}")
    else:
        print("\nRequest is clear. Ready to proceed.")

    # Example 2: Specific request
    print("\n\n" + "=" * 60)
    print("Example 2: Specific Request")
    print("=" * 60)

    specific_request = (
        "Create a Python function named validate_email "
        "that takes a string and returns True if it's "
        "a valid email format"
    )
    print(f"Request: {specific_request}")

    result2 = identify_ambiguities(specific_request)

    print(
        f"\nAmbiguities: {result2['has_ambiguities']}"
    )
    if result2["questions"]:
        print("Questions:", result2["questions"])


if __name__ == "__main__":
    main()
