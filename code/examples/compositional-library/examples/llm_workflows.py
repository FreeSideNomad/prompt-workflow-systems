#!/usr/bin/env python3
"""
LLM workflow composition examples.

Demonstrates using the compositional framework
with actual LLM operations.
"""

import sys
import os
import json

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..")
)
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../../..")
)

from common import create_client
from framework import (
    sequence,
    parallel,
    nest,
    WorkflowBuilder
)


def create_summarizer(client):
    """Create a text summarization function."""
    def summarize(text: str) -> str:
        prompt = f"""Summarize the following text in 1-2
sentences:

{text}"""
        return client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=150
        )
    return summarize


def create_sentiment_analyzer(client):
    """Create a sentiment analysis function."""
    def analyze_sentiment(text: str) -> str:
        prompt = f"""Analyze the sentiment of this text.
Respond with only: positive, negative, or neutral.

Text: {text}"""
        return client.complete(
            prompt=prompt,
            temperature=0.0,
            max_tokens=10
        ).strip().lower()
    return analyze_sentiment


def create_key_extractor(client):
    """Create a key phrase extraction function."""
    def extract_keys(text: str) -> list:
        prompt = f"""Extract 3-5 key phrases from this text.
Return as a JSON array of strings.

Text: {text}"""
        response = client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=100
        )
        # Extract JSON from response
        try:
            # Try to parse directly
            return json.loads(response)
        except:
            # Try to extract JSON array from text
            import re
            match = re.search(r'\[.*?\]', response, re.DOTALL)
            if match:
                return json.loads(match.group())
            return []
    return extract_keys


def example_parallel_analysis():
    """
    Demonstrate parallel LLM analysis.

    Runs multiple LLM operations concurrently on the
    same input text.
    """
    print("=" * 60)
    print("EXAMPLE 1: Parallel Analysis")
    print("=" * 60)

    client = create_client()

    # Create analysis functions
    summarize = create_summarizer(client)
    analyze_sentiment = create_sentiment_analyzer(client)
    extract_keys = create_key_extractor(client)

    # Compose parallel workflow
    analysis_pipeline = parallel(
        summarize,
        analyze_sentiment,
        extract_keys
    )

    text = """
    Compositional workflow libraries enable developers
    to build complex AI systems by combining simple,
    reusable components. This approach reduces code
    duplication, improves maintainability, and makes
    workflows easier to test and reason about. By
    providing operators like sequence, parallel, and
    nest, these libraries empower developers to express
    sophisticated patterns with minimal code.
    """

    print("Analyzing text (parallel execution)...")
    print(f"Input length: {len(text)} characters\n")

    results = analysis_pipeline.execute(text.strip())

    print("Results:")
    print(f"\nSummary:\n{results[0]}")
    print(f"\nSentiment: {results[1]}")
    print(f"\nKey phrases: {results[2]}")
    print()


def example_sequential_refinement():
    """
    Demonstrate sequential LLM refinement.

    Each step builds on the previous step's output.
    """
    print("=" * 60)
    print("EXAMPLE 2: Sequential Refinement")
    print("=" * 60)

    client = create_client()

    # Step 1: Generate draft
    def generate_draft(topic: str) -> str:
        prompt = f"""Write a brief 2-sentence
introduction about: {topic}"""
        return client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=100
        )

    # Step 2: Add technical details
    def add_details(draft: str) -> str:
        prompt = f"""Expand this draft with one sentence
about technical implementation:

{draft}"""
        return client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=150
        )

    # Step 3: Polish
    def polish(text: str) -> str:
        prompt = f"""Make this text more concise and
professional:

{text}"""
        return client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=150
        )

    # Compose sequential workflow
    refinement_pipeline = sequence(
        generate_draft,
        add_details,
        polish
    )

    topic = "compositional workflow patterns"

    print(f"Topic: {topic}")
    print("\nRefining through sequential steps...")

    result = refinement_pipeline.execute(topic)

    print(f"\nFinal output:\n{result}")
    print()


def example_builder_api():
    """
    Demonstrate WorkflowBuilder API.

    Shows fluent interface for building workflows.
    """
    print("=" * 60)
    print("EXAMPLE 3: WorkflowBuilder API")
    print("=" * 60)

    client = create_client()

    # Build workflow using fluent API
    builder = WorkflowBuilder(
        name="content_pipeline",
        description="Process and analyze content"
    )

    builder.add_step(
        "preprocess",
        lambda x: x.strip()
    )

    builder.add_parallel(
        lambda x: len(x.split()),
        create_sentiment_analyzer(client)
    )

    builder.add_step(
        "format",
        lambda results: {
            "word_count": results[0],
            "sentiment": results[1]
        }
    )

    workflow = builder.build()

    text = """
    This compositional approach is fantastic! It makes
    building complex workflows much easier.
    """

    print("Workflow visualization:")
    print(workflow.visualize())

    print("\nExecuting workflow...")
    result = workflow.run(text.strip())

    print(f"\nResults: {result}")
    print()


def main():
    """Run all LLM workflow examples."""
    try:
        example_parallel_analysis()
        example_sequential_refinement()
        example_builder_api()
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure to set environment variables:")
        print("  export PROMPT_API_KEY='your-key'")
        print("  export PROMPT_API_MODEL='claude-...'")


if __name__ == "__main__":
    main()
