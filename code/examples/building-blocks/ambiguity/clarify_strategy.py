#!/usr/bin/env python3
"""
Clarifying agent that identifies and resolves ambiguities.

This agent detects unclear requirements and asks targeted
questions before proceeding with execution.
"""

import sys
import os
import json
from typing import Dict, List, Optional, Tuple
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


class ClarifyingAgent:
    """Agent that asks questions when input is unclear."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize clarifying agent.

        Args:
            api_key: API key (or from env)
        """
        self.client = create_client()

    def detect_ambiguities(
        self, task: str
    ) -> Tuple[bool, List[str]]:
        """
        Detect ambiguous or unclear aspects of a task.

        Args:
            task: Task description to analyze

        Returns:
            (has_ambiguities, list_of_questions)
        """
        system = """You are a clarification specialist.
Identify ambiguous or unclear aspects of tasks and
formulate specific questions.

Respond in JSON format:
{
  "has_ambiguities": true/false,
  "questions": ["question1", "question2", ...]
}

Ask about:
- Missing parameters or constraints
- Unclear success criteria
- Ambiguous terms or requirements
- Format/style preferences"""

        prompt = (
            f"Analyze this task for ambiguities:\n\n"
            f"{task}\n\n"
            "Identify what needs clarification."
        )

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.3,
            max_tokens=1000,
        )

        # Parse JSON response
        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return (
            data["has_ambiguities"],
            data.get("questions", []),
        )

    def execute_task(
        self, task: str, clarifications: Dict[str, str] = None
    ) -> str:
        """
        Execute task with clarifications incorporated.

        Args:
            task: Original task description
            clarifications: Dict of question -> answer pairs

        Returns:
            Task result
        """
        system = """You are a meticulous executor. Follow
instructions precisely and produce high-quality
results."""

        # Build prompt with clarifications
        prompt_parts = [f"Task: {task}"]

        if clarifications:
            prompt_parts.append("\nClarifications provided:")
            for question, answer in clarifications.items():
                prompt_parts.append(f"Q: {question}")
                prompt_parts.append(f"A: {answer}")

        prompt_parts.append("\nExecute this task:")
        prompt = "\n".join(prompt_parts)

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.5,
            max_tokens=2000,
        )

        return response

    def process_with_clarification(
        self,
        task: str,
        auto_clarifications: Dict[str, str] = None,
    ) -> str:
        """
        Process task, asking for clarification if needed.

        Args:
            task: Task to execute
            auto_clarifications: Pre-provided answers to
                               common questions

        Returns:
            Task result or clarification request
        """
        print("=" * 70)
        print("CLARIFYING AGENT WORKFLOW")
        print("=" * 70)

        # Step 1: Detect ambiguities
        print("\n[DETECTING AMBIGUITIES]")
        has_ambiguities, questions = self.detect_ambiguities(
            task
        )

        if not has_ambiguities or not questions:
            print(
                "  No ambiguities detected. "
                "Proceeding with execution."
            )
            return self.execute_task(task)

        print(f"  Found {len(questions)} ambiguities:")
        for i, q in enumerate(questions, 1):
            print(f"    {i}. {q}")

        # Step 2: Use provided clarifications or ask user
        clarifications = {}
        unresolved = []

        for question in questions:
            if (
                auto_clarifications
                and question in auto_clarifications
            ):
                clarifications[question] = auto_clarifications[
                    question
                ]
                print(f"\n  [RESOLVED] {question}")
                print(
                    f"    Answer: "
                    f"{auto_clarifications[question]}"
                )
            else:
                unresolved.append(question)

        # If unresolved questions remain, return them
        if unresolved:
            print("\n[CLARIFICATION NEEDED]")
            print("  Please answer these questions:")
            for i, q in enumerate(unresolved, 1):
                print(f"    {i}. {q}")
            return "CLARIFICATION_NEEDED"

        # Step 3: Execute with clarifications
        print("\n[EXECUTING TASK]")
        result = self.execute_task(task, clarifications)
        return result


def main():
    """Run example clarifying agent."""

    agent = ClarifyingAgent()

    # Example 1: Ambiguous task
    print("=" * 70)
    print("EXAMPLE 1: Ambiguous Task")
    print("=" * 70)

    ambiguous_task = (
        "Summarize this document about machine learning"
    )

    print(f"\nTask: {ambiguous_task}")
    result = agent.process_with_clarification(ambiguous_task)

    if result != "CLARIFICATION_NEEDED":
        print("\n[RESULT]")
        print(result)

    # Example 2: Task with pre-provided clarifications
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Pre-provided Clarifications")
    print("=" * 70)

    task2 = "Write a function to validate email addresses"
    clarifications = {
        "What programming language?": "Python",
        "What validation rules?": (
            "RFC 5322 standard, allow common formats"
        ),
        "Should it handle internationalized domains?": (
            "No, ASCII only"
        ),
    }

    print(f"\nTask: {task2}")
    result2 = agent.process_with_clarification(
        task2, auto_clarifications=clarifications
    )

    if result2 != "CLARIFICATION_NEEDED":
        print("\n[RESULT]")
        print(result2)


if __name__ == "__main__":
    main()
