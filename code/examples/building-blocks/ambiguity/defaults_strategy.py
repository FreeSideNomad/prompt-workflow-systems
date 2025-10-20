#!/usr/bin/env python3
"""
Defaulting agent that applies sensible defaults to
ambiguous tasks.

When requirements are unclear, this agent uses reasonable
defaults instead of asking questions, documenting what
defaults were applied.
"""

import sys
import os
from typing import Dict, Any, Optional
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


class DefaultingAgent:
    """Agent with sensible defaults for ambiguous inputs."""

    # Define reasonable defaults for common parameters
    DEFAULTS = {
        "summary_length": "2-3 paragraphs",
        "code_style": "PEP 8 (Python), idiomatic patterns",
        "output_format": "markdown",
        "detail_level": "medium",
        "tone": "professional",
        "include_examples": True,
        "max_items": 10,
        "sort_order": "relevance",
    }

    def __init__(
        self,
        api_key: Optional[str] = None,
        custom_defaults: Dict[str, Any] = None,
    ):
        """
        Initialize defaulting agent.

        Args:
            api_key: API key (or from env)
            custom_defaults: Override default parameters
        """
        self.client = create_client()

        # Merge custom defaults with built-in defaults
        self.defaults = {**self.DEFAULTS}
        if custom_defaults:
            self.defaults.update(custom_defaults)

    def process_with_defaults(
        self, task: str, **overrides
    ) -> Dict[str, Any]:
        """
        Process task with defaults applied.

        Args:
            task: Task description (may be ambiguous)
            **overrides: Explicit parameter overrides

        Returns:
            Dict with result and applied_defaults

        Example:
            >>> agent = DefaultingAgent()
            >>> result = agent.process_with_defaults(
            ...     "Write a function to sort a list",
            ...     code_style="Google Python Style"
            ... )
            >>> print(result['output'])
            >>> print(
            ...     f"Defaults: {result['applied_defaults']}"
            ... )
        """
        # Merge defaults with explicit overrides
        params = {**self.defaults, **overrides}

        # Track which defaults were actually applied
        applied_defaults = {
            k: v for k, v in params.items() if k not in overrides
        }

        # Build enhanced prompt with explicit defaults
        default_text = "\n".join(
            f"- {k.replace('_', ' ').title()}: {v}"
            for k, v in params.items()
        )

        system = """You are a helpful assistant that follows
specifications precisely. When defaults are provided,
apply them consistently."""

        prompt = f"""Task: {task}

Apply these parameters (unless the task specifies
otherwise):
{default_text}

Execute the task:"""

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.5,
            max_tokens=2000,
        )

        return {
            "output": response,
            "applied_defaults": applied_defaults,
            "overrides": overrides,
        }

    def get_defaults_summary(self) -> str:
        """Get human-readable summary of current defaults."""
        lines = ["Current defaults:"]
        for key, value in self.defaults.items():
            lines.append(
                f"  - {key.replace('_', ' ').title()}: {value}"
            )
        return "\n".join(lines)


def main():
    """Run example defaulting agent."""

    print("=" * 70)
    print("DEFAULTING AGENT EXAMPLE")
    print("=" * 70)

    agent = DefaultingAgent()

    # Show configured defaults
    print("\n" + agent.get_defaults_summary())

    # Example 1: Use all defaults
    print("\n\n" + "=" * 70)
    print("EXAMPLE 1: Using defaults")
    print("=" * 70)

    task1 = (
        "Summarize the key benefits of "
        "microservices architecture"
    )
    result1 = agent.process_with_defaults(task1)

    print(f"\nTask: {task1}")
    print(
        f"\nApplied defaults: "
        f"{len(result1['applied_defaults'])} parameters"
    )
    for k, v in result1["applied_defaults"].items():
        print(f"  - {k}: {v}")

    print(f"\nOutput:\n{result1['output']}")

    # Example 2: Override specific defaults
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: With overrides")
    print("=" * 70)

    task2 = "Write a function to calculate factorial"
    result2 = agent.process_with_defaults(
        task2,
        code_style="Functional programming style",
        include_examples=True,
        detail_level="high",
    )

    print(f"\nTask: {task2}")
    print(f"\nOverrides: {result2['overrides']}")
    print(
        f"Applied defaults: "
        f"{len(result2['applied_defaults'])} parameters"
    )

    print(f"\nOutput:\n{result2['output']}")

    # Example 3: Custom defaults for domain-specific use
    print("\n\n" + "=" * 70)
    print("EXAMPLE 3: Custom defaults")
    print("=" * 70)

    custom_agent = DefaultingAgent(
        custom_defaults={
            "output_format": "JSON",
            "code_style": "Java enterprise patterns",
            "include_examples": False,
        }
    )

    print("\n" + custom_agent.get_defaults_summary())

    task3 = "Create a user authentication function"
    result3 = custom_agent.process_with_defaults(task3)

    print(f"\nTask: {task3}")
    print(f"\nOutput:\n{result3['output'][:300]}...")


if __name__ == "__main__":
    main()
