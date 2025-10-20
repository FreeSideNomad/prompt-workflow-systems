#!/usr/bin/env python3
"""
Basic Prompt Chaining pattern example.

Demonstrates sequential chaining of specialized prompts
for code review.
"""

import sys
import os
from typing import List, Dict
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


class PromptChain:
    """Sequential chain of specialized prompts."""

    def __init__(self):
        self.client = create_client()
        self.chain: List[Dict[str, str]] = []

    def add_prompt(self, name: str, template: str):
        """Add prompt to chain."""
        self.chain.append({
            "name": name,
            "template": template
        })
        return self

    def run(self, initial_input: str) -> Dict[str, str]:
        """Execute chain sequentially."""
        state = {"input": initial_input}
        current_output = initial_input

        print(f"Starting chain with {len(self.chain)} "
              f"prompts\n")

        for i, prompt_spec in enumerate(self.chain, 1):
            name = prompt_spec["name"]
            template = prompt_spec["template"]

            print(f"Prompt {i}/{len(self.chain)}: {name}")
            print("-" * 60)

            # Inject previous output
            prompt = template.replace(
                "{input}",
                current_output
            )

            # Call LLM
            response = self.client.complete(
                prompt=prompt,
                temperature=0.5,
                max_tokens=500
            )

            current_output = response
            state[name] = current_output

            print(f"Output preview: "
                  f"{current_output[:80]}...")
            print()

        state["final_output"] = current_output
        return state


def main():
    """Run prompt chaining example."""

    print("=" * 60)
    print("PROMPT CHAINING PATTERN")
    print("=" * 60)
    print()

    # Create chain for code review
    chain = PromptChain()

    chain.add_prompt(
        "analyze",
        """Analyze this code for potential issues:

{input}

List all issues you find:"""
    ).add_prompt(
        "prioritize",
        """Issues found:
{input}

Prioritize these by severity (critical/high/medium/low):"""
    ).add_prompt(
        "explain",
        """Prioritized issues:
{input}

Explain the top 2-3 most critical issues in detail:"""
    ).add_prompt(
        "suggest",
        """Critical issues:
{input}

Suggest specific fixes for each issue:"""
    )

    # Sample code with issues
    code = """
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)

def process_data(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result

# Usage
nums = [1, 2, 3, 4, 5]
avg = calculate_average(nums)
print("Average:", avg)

empty_list = []
avg2 = calculate_average(empty_list)  # Problem!
print("Empty average:", avg2)
"""

    print("Code to review:")
    print("-" * 60)
    print(code)
    print()
    print("=" * 60)
    print()

    # Run chain
    result = chain.run(code)

    # Display final output
    print("=" * 60)
    print("FINAL SUGGESTIONS")
    print("=" * 60)
    print()
    print(result["suggest"])
    print()


if __name__ == "__main__":
    main()
