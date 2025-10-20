#!/usr/bin/env python3
"""
Basic composition examples.

Demonstrates the three core composition operators:
- sequence(): Execute steps in order
- parallel(): Execute steps concurrently
- nest(): Organize complex workflows
"""

import sys
import os

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..")
)

from framework import sequence, parallel, nest


def example_sequence():
    """Demonstrate sequential composition."""
    print("=" * 60)
    print("EXAMPLE 1: Sequential Composition")
    print("=" * 60)

    # Create a sequence of data transformations
    pipeline = sequence(
        lambda x: x.strip(),
        lambda x: x.lower(),
        lambda x: x.replace(" ", "_"),
        lambda x: f"processed_{x}"
    )

    input_text = "  Hello World  "
    result = pipeline.execute(input_text)

    print(f"Input:  '{input_text}'")
    print(f"Output: '{result}'")
    print()


def example_parallel():
    """Demonstrate parallel composition."""
    print("=" * 60)
    print("EXAMPLE 2: Parallel Composition")
    print("=" * 60)

    # Process data in multiple ways concurrently
    analyzers = parallel(
        lambda x: len(x),
        lambda x: x.upper(),
        lambda x: x.split(),
        lambda x: x.count(" ")
    )

    input_text = "hello world from composition"
    results = analyzers.execute(input_text)

    print(f"Input: '{input_text}'")
    print("Parallel results:")
    print(f"  - Length: {results[0]}")
    print(f"  - Uppercase: {results[1]}")
    print(f"  - Words: {results[2]}")
    print(f"  - Space count: {results[3]}")
    print()


def example_nested():
    """Demonstrate nested composition."""
    print("=" * 60)
    print("EXAMPLE 3: Nested Composition")
    print("=" * 60)

    # Create reusable sub-workflows
    preprocessing = nest(
        "preprocessing",
        lambda x: x.strip(),
        lambda x: x.lower()
    )

    tokenization = nest(
        "tokenization",
        lambda x: x.split(),
        lambda x: [w for w in x if len(w) > 2]
    )

    # Compose them into a main workflow
    text_pipeline = sequence(
        preprocessing,
        tokenization,
        lambda x: sorted(set(x))
    )

    input_text = "  The Quick BROWN Fox  "
    result = text_pipeline.execute(input_text)

    print(f"Input:  '{input_text}'")
    print(f"Output: {result}")
    print()


def example_complex():
    """Demonstrate complex nested composition."""
    print("=" * 60)
    print("EXAMPLE 4: Complex Composition")
    print("=" * 60)

    # Combine sequence, parallel, and nesting
    stats_collectors = parallel(
        lambda words: len(words),
        lambda words: sum(len(w) for w in words),
        lambda words: max(len(w) for w in words)
            if words else 0
    )

    text_analysis = sequence(
        # Step 1: Preprocess
        nest(
            "clean",
            lambda x: x.strip(),
            lambda x: x.lower()
        ),
        # Step 2: Tokenize
        lambda x: x.split(),
        # Step 3: Collect stats in parallel
        stats_collectors,
        # Step 4: Format results
        lambda stats: {
            "word_count": stats[0],
            "total_chars": stats[1],
            "longest_word": stats[2]
        }
    )

    input_text = (
        "  Compositional workflows ENABLE powerful patterns  "
    )
    result = text_analysis.execute(input_text)

    print(f"Input: '{input_text}'")
    print("Analysis results:")
    for key, value in result.items():
        print(f"  - {key}: {value}")
    print()


def main():
    """Run all basic composition examples."""
    example_sequence()
    example_parallel()
    example_nested()
    example_complex()


if __name__ == "__main__":
    main()
