#!/usr/bin/env python3
"""
Complete modular code assistant using all building blocks.

Demonstrates integration of:
- Roles (Planner, Coder, Reviewer)
- Skills (modular prompt templates)
- Contracts (validated structured outputs)
- Ambiguity handling (clarification + defaults)
"""

import sys
import os
import json
from typing import Dict, Any, Optional, List
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../..", ".env")
)

from pydantic import BaseModel, Field, ValidationError
from common import create_client


# ===== CONTRACTS =====


class PlanOutput(BaseModel):
    """Contract for planning output."""

    steps: List[str] = Field(..., min_length=1)
    language: str
    complexity: str


class CodeOutput(BaseModel):
    """Contract for code generation output."""

    code: str
    language: str
    explanation: str


class ReviewOutput(BaseModel):
    """Contract for code review output."""

    score: int = Field(..., ge=1, le=10)
    issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    approved: bool


# ===== ROLES =====


class RoleLibrary:
    """Library of specialized role prompts."""

    PLANNER = """You are a software architect and planner.
Create detailed, step-by-step plans for implementing code.
Consider edge cases, error handling, and best practices.
Respond with JSON: {"steps": [...], "language": "...",
"complexity": "low|medium|high"}"""

    CODER = """You are an expert software engineer.
Write clean, well-documented, production-ready code.
Include:
- Docstrings and comments
- Type hints
- Error handling
- Example usage"""

    REVIEWER = """You are a critical code reviewer.
Evaluate code for bugs, style, performance, and security.
Respond with JSON: {"score": 1-10, "issues": [...],
"suggestions": [...], "approved": true/false}"""


# ===== MODULAR CODE ASSISTANT =====


class CodeAssistant:
    """Modular code assistant integrating all building
    blocks."""

    # Sensible defaults
    DEFAULTS = {
        "language": "Python",
        "style": "PEP 8",
        "include_tests": False,
        "min_quality_score": 8,
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize code assistant.

        Args:
            api_key: API key (or from env)
        """
        self.client = create_client()
        self.roles = RoleLibrary()
        self.conversation_history: List[Dict] = []

    def detect_clarifications_needed(
        self, request: str
    ) -> List[str]:
        """
        Detect if request needs clarification.

        Args:
            request: User request

        Returns:
            List of clarification questions
            (empty if none needed)
        """
        system = """Identify if this coding request is clear
enough to execute. Respond with JSON: {"questions":
["question1", ...]} If clear, return empty list."""

        prompt = (
            f"Request: {request}\n\n"
            "What clarifications are needed?"
        )

        response = self.client.complete(
            prompt=prompt,
            system=system,
            temperature=0.0,
            max_tokens=500,
        )

        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return data.get("questions", [])

    def plan(self, request: str, **params) -> PlanOutput:
        """
        Create implementation plan.

        Args:
            request: Coding request
            **params: Override defaults

        Returns:
            Validated plan
        """
        merged_params = {**self.DEFAULTS, **params}

        prompt = f"""Request: {request}

Language: {merged_params['language']}
Style: {merged_params['style']}

Create a detailed implementation plan:"""

        response = self.client.complete(
            prompt=prompt,
            system=self.roles.PLANNER,
            temperature=0.3,
            max_tokens=1500,
        )

        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return PlanOutput(**data)

    def code(self, plan: PlanOutput) -> CodeOutput:
        """
        Generate code from plan.

        Args:
            plan: Implementation plan

        Returns:
            Validated code output
        """
        steps_text = "\n".join(
            f"{i+1}. {s}" for i, s in enumerate(plan.steps)
        )

        prompt = (
            f"Implement this plan in {plan.language}:\n\n"
            f"{steps_text}\n\n"
            "Provide complete, working code:"
        )

        response = self.client.complete(
            prompt=prompt,
            system=self.roles.CODER,
            temperature=0.5,
            max_tokens=3000,
        )

        text = response

        # Extract code from markdown blocks if present
        if "```" in text:
            code_start = text.find("```") + 3
            # Skip language identifier
            if "\n" in text[code_start:]:
                code_start = text.find("\n", code_start) + 1
            code_end = text.find("```", code_start)
            code = text[code_start:code_end].strip()
            explanation = text[: text.find("```")].strip()
        else:
            code = text
            explanation = "Code implementation"

        return CodeOutput(
            code=code,
            language=plan.language,
            explanation=explanation or "Code implementation",
        )

    def review(self, code_output: CodeOutput) -> ReviewOutput:
        """
        Review generated code.

        Args:
            code_output: Generated code to review

        Returns:
            Validated review
        """
        prompt = (
            f"Review this {code_output.language} code:\n\n"
            f"```{code_output.language}\n"
            f"{code_output.code}\n```\n\n"
            "Evaluate quality:"
        )

        response = self.client.complete(
            prompt=prompt,
            system=self.roles.REVIEWER,
            temperature=0.0,
            max_tokens=1500,
        )

        text = response
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return ReviewOutput(**data)

    def process_request(
        self,
        request: str,
        clarifications: Dict[str, str] = None,
        **overrides,
    ) -> Dict[str, Any]:
        """
        Process complete coding request through full
        workflow.

        Args:
            request: Coding request
            clarifications: Answers to clarification
                          questions
            **overrides: Override default parameters

        Returns:
            Dict with result and metadata

        Example:
            >>> assistant = CodeAssistant()
            >>> result = assistant.process_request(
            ...     "Create a function to validate emails",
            ...     language="Python",
            ...     min_quality_score=8
            ... )
            >>> print(result['code'])
        """
        print("=" * 70)
        print("CODE ASSISTANT WORKFLOW")
        print("=" * 70)

        # Step 1: Check for clarifications needed
        print("\n[1. CHECKING FOR AMBIGUITIES]")
        questions = self.detect_clarifications_needed(request)

        if questions and not clarifications:
            print("  Clarification needed:")
            for i, q in enumerate(questions, 1):
                print(f"    {i}. {q}")
            return {
                "status": "needs_clarification",
                "questions": questions,
            }

        print("  No clarifications needed. Proceeding...")

        # Step 2: Plan
        print("\n[2. PLANNING]")
        plan = self.plan(request, **overrides)
        print(f"  Language: {plan.language}")
        print(f"  Steps: {len(plan.steps)}")
        print(f"  Complexity: {plan.complexity}")

        # Step 3: Generate code
        print("\n[3. CODING]")
        code_output = self.code(plan)
        print(
            f"  Generated {len(code_output.code)} "
            "characters of code"
        )

        # Step 4: Review
        print("\n[4. REVIEWING]")
        review = self.review(code_output)
        print(f"  Score: {review.score}/10")
        print(f"  Approved: {review.approved}")

        if review.issues:
            print(f"  Issues: {len(review.issues)}")

        # Check quality threshold
        min_score = overrides.get(
            "min_quality_score", self.DEFAULTS["min_quality_score"]
        )

        if review.score < min_score:
            print(
                f"\n  [WARNING] Score below threshold "
                f"({min_score})"
            )

        # Return complete result
        return {
            "status": "completed",
            "code": code_output.code,
            "language": code_output.language,
            "explanation": code_output.explanation,
            "plan": plan.model_dump(),
            "review": review.model_dump(),
            "approved": review.approved and review.score >= min_score,
        }


def main():
    """Run example code assistant workflows."""

    assistant = CodeAssistant()

    # Example 1: Clear request
    print("=" * 70)
    print("EXAMPLE 1: Clear Request")
    print("=" * 70)

    request1 = (
        "Create a Python function to calculate the "
        "Fibonacci sequence up to n terms"
    )

    result1 = assistant.process_request(
        request1, language="Python", min_quality_score=7
    )

    if result1["status"] == "completed":
        print("\n" + "=" * 70)
        print("FINAL CODE")
        print("=" * 70)
        print(result1["code"])
        print(f"\nApproved: {result1['approved']}")
        print(f"Review score: {result1['review']['score']}/10")

    # Example 2: Request needing clarification
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Ambiguous Request")
    print("=" * 70)

    request2 = "Write a sorting function"

    result2 = assistant.process_request(request2)

    if result2["status"] == "needs_clarification":
        print("\nClarification questions:")
        for q in result2["questions"]:
            print(f"  - {q}")

        # Provide clarifications and retry
        clarifications = {
            "What programming language?": "Python",
            "What sorting algorithm?": "Quick sort",
            "What data type to sort?": "List of integers",
        }

        print("\nRetrying with clarifications...")
        result2_clarified = assistant.process_request(
            request2, clarifications=clarifications
        )

        if result2_clarified["status"] == "completed":
            print("\n[SUCCESS] Code generated")
            print(
                f"Score: "
                f"{result2_clarified['review']['score']}/10"
            )


if __name__ == "__main__":
    main()
