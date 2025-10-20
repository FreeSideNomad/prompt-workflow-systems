#!/usr/bin/env python3
"""
Basic ReAct (Reasoning + Acting) example.

Demonstrates the ReAct pattern: interleaving reasoning
(Thought), action execution (Action), and observations
(Observation) to solve problems.
"""

import sys
import os
import re

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

from common import create_client


# Simple tool implementations
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression."""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def search(query: str) -> str:
    """Simulate a search tool (mock implementation)."""
    # Mock search results
    knowledge = {
        "eiffel tower height": "324 meters",
        "paris population": "2.16 million",
        "france capital": "Paris",
    }

    query_lower = query.lower()
    for key, value in knowledge.items():
        if key in query_lower:
            return value

    return "No results found"


TOOLS = {
    "calculator": calculator,
    "search": search,
}


def parse_action(text: str) -> tuple[str, str] | None:
    """
    Parse action from LLM response.

    Expected format: Action: tool_name[argument]
    """
    match = re.search(
        r"Action:\s*(\w+)\[(.*?)\]",
        text,
        re.IGNORECASE
    )
    if match:
        tool = match.group(1).lower()
        arg = match.group(2)
        return (tool, arg)
    return None


def react_agent(question: str, max_steps: int = 5) -> str:
    """
    Run a ReAct agent to answer a question.

    Args:
        question: Question to answer
        max_steps: Maximum reasoning steps

    Returns:
        Final answer
    """
    client = create_client()

    system_prompt = """
You are a helpful assistant that solves problems using
a reasoning and acting loop.

Available tools:
- calculator[expression]: Evaluate math expressions
- search[query]: Search for factual information

Format your responses as:
Thought: [your reasoning]
Action: tool_name[argument]

After each action, you'll receive:
Observation: [result]

When you have the final answer, respond with:
Answer: [your final answer]
"""

    conversation = f"Question: {question}\n\n"

    for step in range(max_steps):
        # Get next thought/action from LLM
        response = client.complete(
            prompt=conversation,
            system=system_prompt,
            temperature=0.0,
            max_tokens=512
        )

        conversation += response + "\n\n"

        # Check if we have a final answer
        if "Answer:" in response:
            match = re.search(
                r"Answer:\s*(.+)",
                response,
                re.IGNORECASE
            )
            if match:
                return match.group(1).strip()

        # Parse and execute action
        action = parse_action(response)
        if action:
            tool_name, arg = action

            if tool_name in TOOLS:
                result = TOOLS[tool_name](arg)
                observation = f"Observation: {result}"
                conversation += observation + "\n\n"
            else:
                conversation += (
                    f"Observation: Unknown tool '{tool_name}'"
                    "\n\n"
                )

    return "Max steps reached without answer"


def main():
    """Run example ReAct problems."""

    # Example 1: Math problem requiring tool use
    question1 = "What is (15 * 8) + 42?"

    print("=" * 60)
    print("EXAMPLE 1: Calculator Tool")
    print("=" * 60)
    print(f"Question: {question1}")
    print("\n" + "-" * 60)
    print("ReAct Process:")
    print("-" * 60)

    answer1 = react_agent(question1)
    print(f"\nFinal Answer: {answer1}")

    # Example 2: Factual lookup
    question2 = "How tall is the Eiffel Tower?"

    print("\n\n" + "=" * 60)
    print("EXAMPLE 2: Search Tool")
    print("=" * 60)
    print(f"Question: {question2}")
    print("\n" + "-" * 60)
    print("ReAct Process:")
    print("-" * 60)

    answer2 = react_agent(question2)
    print(f"\nFinal Answer: {answer2}")


if __name__ == "__main__":
    main()
