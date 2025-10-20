#!/usr/bin/env python3
"""
Contract-based multi-agent orchestration.

Demonstrates how different agents communicate through
well-defined data contracts for reliable workflows.
"""

import sys
import os
import json
from typing import List, Dict, Any
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "../../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../../..", ".env")
)

from pydantic import BaseModel, Field, ValidationError
from common import create_client


# Define contracts for each agent's input/output
class PlannerOutput(BaseModel):
    """Contract for planner agent output."""

    goal: str
    steps: List[str] = Field(..., min_length=1)
    estimated_complexity: str = Field(
        ..., pattern="^(low|medium|high)$"
    )


class ExecutorOutput(BaseModel):
    """Contract for executor agent output."""

    result: str
    success: bool
    issues_encountered: List[str] = Field(
        default_factory=list
    )


class ReviewerOutput(BaseModel):
    """Contract for reviewer agent output."""

    approved: bool
    score: int = Field(..., ge=1, le=10)
    feedback: str
    critical_issues: List[str] = Field(default_factory=list)


class ContractBasedOrchestrator:
    """Orchestrator enforcing contracts between agents."""

    def __init__(self):
        """Initialize orchestrator with API client."""
        self.client = create_client()

    def run_planner(self, goal: str) -> PlannerOutput:
        """
        Plan agent: Create structured plan.

        Args:
            goal: Objective to achieve

        Returns:
            Validated PlannerOutput
        """
        system = """You are a planner. Create step-by-step
plans. Respond with JSON: {"goal": "...", "steps": [...],
"estimated_complexity": "low|medium|high"}"""

        prompt = f"Create a plan for: {goal}"

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.3,
            max_tokens=1500,
        )

        # Parse and validate
        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return PlannerOutput(**data)

    def run_executor(
        self, plan: PlannerOutput
    ) -> ExecutorOutput:
        """
        Executor agent: Execute plan.

        Args:
            plan: Validated plan from planner

        Returns:
            Validated ExecutorOutput
        """
        system = """You are an executor. Follow plans and
produce results. Respond with JSON: {"result": "...",
"success": true/false, "issues_encountered": [...]}"""

        steps_text = "\n".join(
            f"{i+1}. {s}" for i, s in enumerate(plan.steps)
        )
        prompt = (
            f"Execute this plan:\n{steps_text}\n\n"
            "Provide the result."
        )

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.5,
            max_tokens=2000,
        )

        # Parse and validate
        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return ExecutorOutput(**data)

    def run_reviewer(
        self, goal: str, result: ExecutorOutput
    ) -> ReviewerOutput:
        """
        Reviewer agent: Evaluate results.

        Args:
            goal: Original goal
            result: Execution result to review

        Returns:
            Validated ReviewerOutput
        """
        system = """You are a quality reviewer. Evaluate
results critically. Respond with JSON: {"approved":
true/false, "score": 1-10, "feedback": "...",
"critical_issues": [...]}"""

        prompt = f"""Goal: {goal}
Result: {result.result}
Success: {result.success}

Evaluate this result."""

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.0,
            max_tokens=1000,
        )

        # Parse and validate
        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return ReviewerOutput(**data)

    def orchestrate(
        self, goal: str, quality_threshold: int = 8
    ) -> Dict[str, Any]:
        """
        Run full workflow with contract validation.

        Args:
            goal: Objective to achieve
            quality_threshold: Minimum acceptable score

        Returns:
            Final result if approved
        """
        print("=" * 70)
        print("CONTRACT-BASED ORCHESTRATION")
        print("=" * 70)

        try:
            # Step 1: Plan
            print("\n[PLANNER]")
            plan = self.run_planner(goal)
            print(f"  Goal: {plan.goal}")
            print(f"  Steps: {len(plan.steps)}")
            print(f"  Complexity: {plan.estimated_complexity}")

            # Step 2: Execute
            print("\n[EXECUTOR]")
            result = self.run_executor(plan)
            print(f"  Success: {result.success}")
            if result.issues_encountered:
                print(f"  Issues: {result.issues_encountered}")

            # Step 3: Review
            print("\n[REVIEWER]")
            review = self.run_reviewer(goal, result)
            print(f"  Approved: {review.approved}")
            print(f"  Score: {review.score}/10")
            print(f"  Feedback: {review.feedback}")

            # Check threshold
            if review.score >= quality_threshold:
                print("\n[SUCCESS] Quality threshold met!")
                return {
                    "status": "success",
                    "result": result.result,
                    "review": review.dict(),
                }
            else:
                print("\n[RETRY NEEDED] Score below threshold")
                return {
                    "status": "retry_needed",
                    "review": review.dict(),
                }

        except ValidationError as e:
            print(f"\n[CONTRACT VIOLATION] {e}")
            return {"status": "error", "error": str(e)}


def main():
    """Run example contract-based orchestration."""

    orchestrator = ContractBasedOrchestrator()

    # Run orchestrated workflow
    goal = (
        "Write a Python function to calculate "
        "compound interest"
    )
    result = orchestrator.orchestrate(
        goal, quality_threshold=7
    )

    if result.get("status") == "success":
        print("\n" + "=" * 70)
        print("FINAL APPROVED RESULT")
        print("=" * 70)
        print(result["result"])


if __name__ == "__main__":
    main()
