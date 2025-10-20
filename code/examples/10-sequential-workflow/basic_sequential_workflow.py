#!/usr/bin/env python3
"""
Basic Sequential Workflow pattern example.

Demonstrates a linear pipeline of processing steps for
creating a research report.
"""

import sys
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../..", ".env")
)

from common import create_client


class WorkflowStep:
    """Single step in sequential workflow."""

    def __init__(self, name: str, prompt_template: str):
        self.name = name
        self.prompt_template = prompt_template
        self.client = create_client()

    def execute(self, context: Dict[str, Any]) -> str:
        """Execute step with context from previous
        steps."""
        prompt = self.prompt_template.format(**context)

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=500
        )

        return response


class SequentialWorkflow:
    """Linear pipeline of processing steps."""

    def __init__(self):
        self.steps: List[WorkflowStep] = []

    def add_step(
        self,
        name: str,
        prompt_template: str
    ):
        """Add step to pipeline."""
        step = WorkflowStep(name, prompt_template)
        self.steps.append(step)
        return self

    def execute(
        self,
        initial_input: str
    ) -> Dict[str, Any]:
        """Run all steps sequentially."""
        context = {"input": initial_input}

        print(f"Starting workflow with {len(self.steps)} "
              f"steps\n")

        for i, step in enumerate(self.steps, 1):
            print(f"Step {i}/{len(self.steps)}: "
                  f"{step.name}")
            print("-" * 60)

            result = step.execute(context)
            context[step.name] = result
            context["previous_output"] = result

            print(f"Output preview: "
                  f"{result[:100]}{'...' if len(result) > 100 else ''}")
            print()

        return context


def main():
    """Run sequential workflow example."""

    print("=" * 60)
    print("SEQUENTIAL WORKFLOW PATTERN")
    print("=" * 60)
    print()

    # Create workflow
    workflow = SequentialWorkflow()

    # Build research report pipeline
    workflow.add_step(
        "gather",
        """Research topic: {input}

Gather 3-5 key facts about this topic:"""
    ).add_step(
        "analyze",
        """Facts gathered:
{gather}

Analyze trends and patterns in these facts:"""
    ).add_step(
        "synthesize",
        """Analysis:
{analyze}

Write a concise executive summary (2-3 paragraphs):"""
    ).add_step(
        "format",
        """Summary:
{synthesize}

Format as a professional markdown report with title,
sections, and bullet points:"""
    )

    # Execute workflow
    topic = "Advances in AI agent architectures in 2025"

    print(f"Topic: {topic}\n")
    print("=" * 60)
    print()

    result = workflow.execute(topic)

    # Display final output
    print("=" * 60)
    print("FINAL REPORT")
    print("=" * 60)
    print()
    print(result["format"])
    print()


if __name__ == "__main__":
    main()
