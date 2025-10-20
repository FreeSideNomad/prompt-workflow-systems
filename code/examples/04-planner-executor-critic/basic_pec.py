#!/usr/bin/env python3
"""
Basic Planner-Executor-Critic (PEC) example.

Demonstrates the PEC pattern: separating planning,
execution, and critique into distinct roles for
better quality output.
"""

import sys
import os
import json
from typing import Dict, Any

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

from common import create_client


class PlannerExecutorCritic:
    """
    Implementation of the PEC pattern.

    Roles:
    - Planner: Creates a plan to achieve the goal
    - Executor: Executes the plan step-by-step
    - Critic: Evaluates the output and suggests
              improvements
    """

    def __init__(self):
        self.client = create_client()

    def plan(self, goal: str) -> str:
        """
        Create a plan to achieve the goal.

        Args:
            goal: The objective to achieve

        Returns:
            A step-by-step plan
        """
        system_prompt = """
You are an expert planner. Given a goal, create a
clear, step-by-step plan to achieve it.

Format your plan as numbered steps.
Be specific and actionable.
"""

        prompt = f"""
Goal: {goal}

Create a detailed plan to achieve this goal:
"""

        plan = self.client.complete(
            prompt=prompt,
            system=system_prompt,
            temperature=0.3,
            max_tokens=1024
        )

        return plan

    def execute(self, goal: str, plan: str) -> str:
        """
        Execute the plan to achieve the goal.

        Args:
            goal: The original goal
            plan: The plan to execute

        Returns:
            The execution result
        """
        system_prompt = """
You are an expert executor. Given a goal and a plan,
produce the final output following the plan carefully.

Focus on quality and completeness.
"""

        prompt = f"""
Goal: {goal}

Plan:
{plan}

Now execute this plan and provide the final output:
"""

        output = self.client.complete(
            prompt=prompt,
            system=system_prompt,
            temperature=0.5,
            max_tokens=2048
        )

        return output

    def critique(self, goal: str, output: str) -> Dict[str, Any]:
        """
        Evaluate the output and suggest improvements.

        Args:
            goal: The original goal
            output: The execution result

        Returns:
            Dict with score and suggestions
        """
        system_prompt = """
You are an expert critic. Evaluate outputs against
goals and provide constructive feedback.

Respond in JSON format:
{
  "score": <1-10>,
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "suggestions": ["suggestion1", "suggestion2"]
}
"""

        prompt = f"""
Goal: {goal}

Output to evaluate:
{output}

Provide your evaluation in JSON format:
"""

        critique_text = self.client.complete(
            prompt=prompt,
            system=system_prompt,
            temperature=0.0,
            max_tokens=1024
        )

        # Try to parse JSON from response
        try:
            # Find JSON in response
            start = critique_text.find("{")
            end = critique_text.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = critique_text[start:end]
                critique_data = json.loads(json_str)
                return critique_data
        except Exception as e:
            print(f"Warning: Could not parse critique as "
                  f"JSON: {e}")

        # Fallback
        return {
            "score": 5,
            "strengths": [],
            "weaknesses": [],
            "suggestions": [critique_text]
        }

    def refine(
        self,
        goal: str,
        output: str,
        critique: Dict[str, Any]
    ) -> str:
        """
        Refine the output based on critique.

        Args:
            goal: The original goal
            output: Current output
            critique: Critique feedback

        Returns:
            Improved output
        """
        system_prompt = """
You are an expert editor. Improve outputs based on
constructive feedback while maintaining strengths.
"""

        suggestions = "\n".join(
            f"- {s}" for s in critique.get("suggestions", [])
        )

        prompt = f"""
Goal: {goal}

Current output:
{output}

Feedback (Score: {critique.get('score', 'N/A')}/10):
Suggestions for improvement:
{suggestions}

Provide an improved version addressing the feedback:
"""

        refined = self.client.complete(
            prompt=prompt,
            system=system_prompt,
            temperature=0.5,
            max_tokens=2048
        )

        return refined

    def run(
        self,
        goal: str,
        max_iterations: int = 3,
        target_score: int = 8
    ) -> str:
        """
        Run the full PEC workflow.

        Args:
            goal: The objective to achieve
            max_iterations: Max refinement iterations
            target_score: Score threshold to stop

        Returns:
            Final refined output
        """
        print(f"\n{'='*60}")
        print("GOAL")
        print(f"{'='*60}")
        print(goal)

        # Planning phase
        print(f"\n{'-'*60}")
        print("PLANNING")
        print(f"{'-'*60}")
        plan = self.plan(goal)
        print(plan)

        # Execution phase
        print(f"\n{'-'*60}")
        print("EXECUTION")
        print(f"{'-'*60}")
        output = self.execute(goal, plan)
        print(output)

        # Critique and refine loop
        for i in range(max_iterations):
            print(f"\n{'-'*60}")
            print(f"CRITIQUE (Iteration {i+1})")
            print(f"{'-'*60}")

            critique = self.critique(goal, output)
            score = critique.get("score", 0)

            print(f"Score: {score}/10")
            if critique.get("strengths"):
                print("\nStrengths:")
                for s in critique["strengths"]:
                    print(f"  ✓ {s}")
            if critique.get("weaknesses"):
                print("\nWeaknesses:")
                for w in critique["weaknesses"]:
                    print(f"  ✗ {w}")
            if critique.get("suggestions"):
                print("\nSuggestions:")
                for s in critique["suggestions"]:
                    print(f"  → {s}")

            # Stop if score is good enough
            if score >= target_score:
                print(f"\nTarget score reached! ({score}/10)")
                break

            # Refine
            print(f"\n{'-'*60}")
            print(f"REFINEMENT (Iteration {i+1})")
            print(f"{'-'*60}")
            output = self.refine(goal, output, critique)
            print(output)

        return output


def main():
    """Run example PEC workflow."""

    pec = PlannerExecutorCritic()

    # Example: Write a product description
    goal = """
Write a compelling product description for a new
smart water bottle that tracks hydration, syncs with
fitness apps, and has a built-in UV purifier.
Target audience: health-conscious millennials.
Length: ~150 words.
"""

    final_output = pec.run(
        goal=goal,
        max_iterations=2,
        target_score=8
    )

    print(f"\n\n{'='*60}")
    print("FINAL OUTPUT")
    print(f"{'='*60}")
    print(final_output)


if __name__ == "__main__":
    main()
