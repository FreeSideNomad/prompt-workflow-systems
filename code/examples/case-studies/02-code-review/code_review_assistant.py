"""
Code Review Assistant - Case Study 2

Demonstrates composition of PEC + Orchestrator-Worker + Skills
patterns for automated code review.

Architecture:
- PEC: Planner creates review plan, Executor reviews code,
  Critic evaluates quality
- Orchestrator-Worker: Orchestrator delegates to specialized
  review workers
- Skills: Modular review skills (security, performance, style,
  documentation)

Usage:
    python code_review_assistant.py <file_or_directory>
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent.parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Add parent directories to path for imports
sys.path.insert(
    0,
    str(Path(__file__).parent.parent.parent.parent)
)

from common import create_client


@dataclass
class ReviewFinding:
    """Represents a single code review finding."""
    severity: str  # critical, high, medium, low, info
    category: str  # security, performance, style, docs
    line_number: Optional[int]
    issue: str
    recommendation: str
    code_snippet: Optional[str] = None


@dataclass
class ReviewResult:
    """Result from a code review."""
    file_path: str
    findings: List[ReviewFinding] = field(default_factory=list)
    summary: str = ""
    score: float = 0.0  # 0-100


@dataclass
class ReviewPlan:
    """Plan for reviewing code files."""
    files: List[str]
    review_aspects: List[str]
    priority_order: List[str]
    rationale: str


class CodeReviewPlanner:
    """
    Planner component of PEC pattern.
    Creates a strategic plan for reviewing code.
    """

    def __init__(self, client):
        self.client = client

    def create_review_plan(
        self,
        files: List[str]
    ) -> ReviewPlan:
        """Create a plan for reviewing the given files."""
        system_prompt = """You are a code review planning expert.
Given a list of files, create a strategic review plan.

Identify:
1. Which aspects to review (security, performance, style,
   documentation)
2. Priority order for reviewing files
3. Rationale for the approach

Focus on maximizing review value and catching critical
issues first."""

        user_prompt = f"""Create a review plan for these files:

{chr(10).join(f'- {f}' for f in files)}

Return a structured plan with:
1. Review aspects (security, performance, style, docs)
2. Priority order (which files first and why)
3. Rationale for this approach

Be concise but thorough."""

        response = self.client.complete(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.7,
            max_tokens=1500
        )

        # Parse response into structured plan
        aspects = self._extract_aspects(response)
        priority = self._extract_priority(response, files)

        return ReviewPlan(
            files=priority,
            review_aspects=aspects,
            priority_order=priority,
            rationale=response
        )

    def _extract_aspects(self, response: str) -> List[str]:
        """Extract review aspects from response."""
        aspects = []
        keywords = {
            'security': 'security',
            'performance': 'performance',
            'style': 'style',
            'documentation': 'documentation',
            'docs': 'documentation'
        }

        response_lower = response.lower()
        for keyword, aspect in keywords.items():
            if keyword in response_lower:
                if aspect not in aspects:
                    aspects.append(aspect)

        # Default if none found
        if not aspects:
            aspects = [
                'security',
                'performance',
                'style',
                'documentation'
            ]

        return aspects

    def _extract_priority(
        self,
        response: str,
        files: List[str]
    ) -> List[str]:
        """Extract priority order from response."""
        # Simple heuristic: prioritize based on file type
        # and mentions in response
        priority = []

        # Files mentioned in response come first
        for file in files:
            filename = os.path.basename(file)
            if filename in response:
                priority.append(file)

        # Add remaining files
        for file in files:
            if file not in priority:
                priority.append(file)

        return priority


class CodeReviewOrchestrator:
    """
    Orchestrator component managing specialized review workers.
    Routes review tasks to appropriate skill-based workers.
    """

    def __init__(self, client, skills_dir: str):
        self.client = client
        self.skills_dir = skills_dir
        self.workers = {}
        self._load_workers()

    def _load_workers(self):
        """Load specialized review workers."""
        from skills.security_review import SecurityReviewer
        from skills.performance_review import (
            PerformanceReviewer
        )
        from skills.style_review import StyleReviewer
        from skills.documentation_review import (
            DocumentationReviewer
        )

        self.workers = {
            'security': SecurityReviewer(self.client),
            'performance': PerformanceReviewer(self.client),
            'style': StyleReviewer(self.client),
            'documentation': DocumentationReviewer(self.client)
        }

    def review_file(
        self,
        file_path: str,
        aspects: List[str]
    ) -> ReviewResult:
        """
        Orchestrate review of a file across multiple aspects.
        """
        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()

        result = ReviewResult(file_path=file_path)

        # Delegate to each specialized worker
        for aspect in aspects:
            if aspect in self.workers:
                worker = self.workers[aspect]
                findings = worker.review(code, file_path)
                result.findings.extend(findings)

        # Calculate overall score
        result.score = self._calculate_score(result.findings)

        return result

    def _calculate_score(
        self,
        findings: List[ReviewFinding]
    ) -> float:
        """Calculate quality score based on findings."""
        if not findings:
            return 100.0

        # Deduct points based on severity
        deductions = {
            'critical': 20,
            'high': 10,
            'medium': 5,
            'low': 2,
            'info': 0
        }

        total_deduction = sum(
            deductions.get(f.severity, 0) for f in findings
        )

        return max(0.0, 100.0 - total_deduction)


class CodeReviewCritic:
    """
    Critic component of PEC pattern.
    Evaluates review quality and provides feedback.
    """

    def __init__(self, client):
        self.client = client

    def evaluate_review(
        self,
        results: List[ReviewResult]
    ) -> Dict[str, any]:
        """Evaluate quality of code review results."""
        system_prompt = """You are a code review quality critic.
Evaluate the thoroughness and accuracy of code reviews.

Consider:
1. Coverage - Did review catch important issues?
2. Balance - Right mix of severity levels?
3. Actionability - Are recommendations clear?
4. False positives - Any questionable findings?

Provide constructive feedback to improve review quality."""

        # Prepare summary of results
        summary = self._summarize_results(results)

        user_prompt = f"""Evaluate this code review:

{summary}

Provide:
1. Overall quality score (0-100)
2. Strengths of the review
3. Gaps or missed issues
4. Recommendations for improvement

Be specific and constructive."""

        response = self.client.complete(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.5,
            max_tokens=2000
        )

        return {
            'evaluation': response,
            'quality_score': self._extract_score(response),
            'summary': summary
        }

    def _summarize_results(
        self,
        results: List[ReviewResult]
    ) -> str:
        """Create summary of review results."""
        lines = [
            f"Files reviewed: {len(results)}",
            ""
        ]

        total_findings = sum(
            len(r.findings) for r in results
        )
        lines.append(f"Total findings: {total_findings}")

        # Count by severity
        severity_counts = {}
        category_counts = {}

        for result in results:
            for finding in result.findings:
                severity_counts[finding.severity] = (
                    severity_counts.get(finding.severity, 0) + 1
                )
                category_counts[finding.category] = (
                    category_counts.get(finding.category, 0) + 1
                )

        lines.append("\nBy severity:")
        for sev, count in sorted(severity_counts.items()):
            lines.append(f"  {sev}: {count}")

        lines.append("\nBy category:")
        for cat, count in sorted(category_counts.items()):
            lines.append(f"  {cat}: {count}")

        # Add sample findings
        lines.append("\nSample findings:")
        for result in results[:2]:  # First 2 files
            if result.findings:
                lines.append(f"\n{result.file_path}:")
                for finding in result.findings[:3]:
                    lines.append(
                        f"  [{finding.severity}] "
                        f"{finding.issue[:80]}"
                    )

        return "\n".join(lines)

    def _extract_score(self, response: str) -> float:
        """Extract quality score from response."""
        # Look for patterns like "85/100" or "score: 85"
        import re

        patterns = [
            r'(\d+)/100',
            r'score[:\s]+(\d+)',
            r'quality[:\s]+(\d+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                return float(match.group(1))

        # Default
        return 75.0


class CodeReviewAssistant:
    """
    Main assistant orchestrating the complete review process.
    Combines PEC pattern with Orchestrator-Worker delegation.
    """

    def __init__(self):
        self.client = create_client()

        # Get skills directory
        current_dir = Path(__file__).parent
        skills_dir = current_dir / "skills"

        # Initialize components
        self.planner = CodeReviewPlanner(self.client)
        self.orchestrator = CodeReviewOrchestrator(
            self.client,
            str(skills_dir)
        )
        self.critic = CodeReviewCritic(self.client)

    def review(
        self,
        target: str,
        verbose: bool = True
    ) -> Dict[str, any]:
        """
        Perform comprehensive code review.

        Args:
            target: File or directory to review
            verbose: Print progress information

        Returns:
            Dictionary with review results and evaluation
        """
        # Step 1: Collect files
        files = self._collect_files(target)

        if verbose:
            print(f"Found {len(files)} Python files to review")
            print()

        # Step 2: Plan (PEC - Planner)
        if verbose:
            print("Planning review strategy...")

        plan = self.planner.create_review_plan(files)

        if verbose:
            print(f"Review aspects: {', '.join(plan.review_aspects)}")
            print(f"Files prioritized: {len(plan.priority_order)}")
            print()

        # Step 3: Execute (PEC - Executor via Orchestrator)
        if verbose:
            print("Executing review...")

        results = []
        for i, file_path in enumerate(plan.priority_order, 1):
            if verbose:
                filename = os.path.basename(file_path)
                print(f"  [{i}/{len(files)}] {filename}")

            result = self.orchestrator.review_file(
                file_path,
                plan.review_aspects
            )
            results.append(result)

        if verbose:
            print()

        # Step 4: Critique (PEC - Critic)
        if verbose:
            print("Evaluating review quality...")

        evaluation = self.critic.evaluate_review(results)

        if verbose:
            print(
                "Quality score: "
                f"{evaluation['quality_score']:.1f}/100"
            )
            print()

        return {
            'plan': plan,
            'results': results,
            'evaluation': evaluation,
            'summary': self._create_summary(results)
        }

    def _collect_files(self, target: str) -> List[str]:
        """Collect Python files from target."""
        target_path = Path(target)

        if target_path.is_file():
            return [str(target_path)]

        # Collect .py files from directory
        files = []
        for py_file in target_path.rglob("*.py"):
            if "__pycache__" not in str(py_file):
                files.append(str(py_file))

        return sorted(files)

    def _create_summary(
        self,
        results: List[ReviewResult]
    ) -> str:
        """Create human-readable summary."""
        lines = ["Code Review Summary", "=" * 70, ""]

        # Overall statistics
        total_findings = sum(
            len(r.findings) for r in results
        )
        avg_score = (
            sum(r.score for r in results) / len(results)
            if results else 0
        )

        lines.append(f"Files reviewed: {len(results)}")
        lines.append(f"Total findings: {total_findings}")
        lines.append(f"Average score: {avg_score:.1f}/100")
        lines.append("")

        # Per-file results
        lines.append("Results by file:")
        lines.append("-" * 70)

        for result in results:
            filename = os.path.basename(result.file_path)
            lines.append(
                f"\n{filename} - Score: {result.score:.1f}/100"
            )

            if result.findings:
                # Group by severity
                by_severity = {}
                for finding in result.findings:
                    if finding.severity not in by_severity:
                        by_severity[finding.severity] = []
                    by_severity[finding.severity].append(finding)

                # Display findings
                for severity in [
                    'critical',
                    'high',
                    'medium',
                    'low',
                    'info'
                ]:
                    if severity in by_severity:
                        findings = by_severity[severity]
                        lines.append(
                            f"\n  [{severity.upper()}] "
                            f"{len(findings)} issue(s)"
                        )

                        for finding in findings[:3]:
                            lines.append(
                                f"    Line {finding.line_number}: "
                                f"{finding.issue[:60]}..."
                            )
                            lines.append(
                                f"      Fix: "
                                f"{finding.recommendation[:60]}..."
                            )
            else:
                lines.append("  No issues found!")

        return "\n".join(lines)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python code_review_assistant.py "
              "<file_or_directory>")
        sys.exit(1)

    target = sys.argv[1]

    if not os.path.exists(target):
        print(f"Error: {target} does not exist")
        sys.exit(1)

    print("Code Review Assistant")
    print("=" * 70)
    print()

    assistant = CodeReviewAssistant()
    result = assistant.review(target, verbose=True)

    print()
    print(result['summary'])
    print()
    print("Evaluation:")
    print("-" * 70)
    print(result['evaluation']['evaluation'])


if __name__ == "__main__":
    main()
