#!/usr/bin/env python3
"""
Summarizer role example.

Demonstrates information synthesizer agent that distills
complex information into concise summaries.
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


SUMMARIZER_ROLE = """You are an expert at distilling
complex information.

Your job is to:
- Extract the most important points
- Present information concisely
- Preserve accuracy (no hallucinations)
- Structure summaries logically

Focus on signal over noise. Every sentence should add
value."""


def summarize_text(
    text: str,
    target_length: str = "2-3 paragraphs",
    focus: str = "",
    system_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Summarize text concisely.

    Args:
        text: The text to summarize
        target_length: Desired summary length
        focus: Specific aspects to emphasize
        system_prompt: Optional override for the
                      summarizer role

    Returns:
        Dictionary with summary and metadata

    Example:
        >>> article = "Long article text..."
        >>> result = summarize_text(
        ...     article, focus="key findings"
        ... )
        >>> print(result['summary'])
    """
    client = create_client()
    system = system_prompt or SUMMARIZER_ROLE

    prompt_parts = [
        f"Summarize this text in {target_length}:"
    ]

    if focus:
        prompt_parts.append(f"\nFocus on: {focus}")

    prompt_parts.extend([f"\nText:\n{text}", "\nSummary:"])
    prompt = "\n".join(prompt_parts)

    response = client.complete(
        prompt=prompt,
        system=system,
        temperature=0.3,
        max_tokens=1024,
    )

    summary = response

    return {
        "summary": summary,
        "original_length": len(text.split()),
        "summary_length": len(summary.split()),
        "compression_ratio": (
            len(text) / len(summary) if summary else 0
        ),
    }


def main():
    """Run example summarizer tasks."""

    print("=" * 60)
    print("SUMMARIZER ROLE EXAMPLE")
    print("=" * 60)

    # Example: Summarize a technical article
    article = """
    Machine learning has transformed software
    development. Deep learning models can now perform
    tasks that were impossible just a decade ago.
    However, these models require substantial
    computational resources and training data. The
    field continues to evolve rapidly with new
    techniques emerging regularly.
    """

    result = summarize_text(
        article,
        target_length="1 sentence",
        focus="main impact",
    )

    print("\nOriginal Text:")
    print("-" * 60)
    print(article.strip())

    print("\n\nSummary Statistics:")
    print("-" * 60)
    print(f"Original: {result['original_length']} words")
    print(f"Summary: {result['summary_length']} words")
    print(
        f"Compression: {result['compression_ratio']:.1f}x"
    )

    print("\n\nSummary:")
    print("-" * 60)
    print(result["summary"])


if __name__ == "__main__":
    main()
