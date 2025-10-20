#!/usr/bin/env python3
"""
Coder role example.

Demonstrates software engineer agent that writes clean,
well-documented code.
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


CODER_ROLE = """You are an expert software engineer.

Your job is to:
- Write clean, efficient, well-documented code
- Follow language idioms and best practices
- Handle edge cases and errors
- Write code that's maintainable and testable

Always include:
- Docstrings/comments
- Type hints (Python)
- Error handling
- Example usage"""


def generate_code(
    specification: str,
    language: str = "Python",
    system_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generate code from a specification.

    Args:
        specification: Description of what the code
                      should do
        language: Programming language (default: Python)
        system_prompt: Optional override for the coder
                      role

    Returns:
        Dictionary with generated code and explanation

    Example:
        >>> spec = "Function to validate email addresses"
        >>> result = generate_code(spec)
        >>> print(result['code'])
    """
    client = create_client()
    system = system_prompt or CODER_ROLE

    prompt = f"""Write {language} code for this
specification:

{specification}

Requirements:
- Include complete, working code
- Add type hints and docstrings
- Handle edge cases
- Include example usage

Provide the code:"""

    response = client.complete(
        prompt=prompt,
        system=system,
        temperature=0.3,
        max_tokens=2048,
    )

    output = response

    # Extract code from markdown if present
    if "```" in output:
        code_start = output.find("```") + 3
        if "\n" in output[code_start:]:
            code_start = output.find("\n", code_start) + 1
        code_end = output.find("```", code_start)
        code = output[code_start:code_end].strip()
    else:
        code = output

    return {
        "code": code,
        "full_response": output,
        "language": language,
    }


def main():
    """Run example coder tasks."""

    print("=" * 60)
    print("CODER ROLE EXAMPLE")
    print("=" * 60)

    # Example: Generate email validator
    spec = """Create a function that validates email
addresses. Must handle common formats and return
True/False."""

    result = generate_code(spec, language="Python")

    print("\nSpecification:")
    print("-" * 60)
    print(spec)

    print("\n\nGenerated Code:")
    print("-" * 60)
    print(result["code"])


if __name__ == "__main__":
    main()
