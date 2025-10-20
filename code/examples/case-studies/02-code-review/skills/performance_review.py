"""
Performance Review Skill - Specialized performance analysis.

Focuses on:
- Algorithmic complexity
- Memory usage patterns
- Database query optimization
- Caching opportunities
- Inefficient loops and operations
"""

import re
from typing import List
from dataclasses import dataclass


@dataclass
class ReviewFinding:
    """Represents a single code review finding."""

    severity: str
    category: str
    line_number: int
    issue: str
    recommendation: str
    code_snippet: str = None


class PerformanceReviewer:
    """Worker specializing in performance review."""

    def __init__(self, client):
        self.client = client
        self.category = "performance"

    def review(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """
        Perform performance-focused code review.

        Args:
            code: Source code to review
            file_path: Path to the file being reviewed

        Returns:
            List of performance findings
        """
        findings = []

        # Pattern-based detection
        findings.extend(self._detect_patterns(code))

        # LLM-based analysis for complex issues
        findings.extend(
            self._llm_performance_analysis(code, file_path)
        )

        return findings

    def _detect_patterns(self, code: str) -> List[ReviewFinding]:
        """Detect performance issues via patterns."""
        findings = []
        lines = code.split("\n")

        for i, line in enumerate(lines, 1):
            # Nested loops (O(n^2) or worse)
            if re.search(r"^\s+for\s+.*:\s*$", line):
                # Check if inside another loop
                prev_lines = lines[max(0, i - 10) : i - 1]
                for prev_line in prev_lines:
                    if re.search(r"^\s+for\s+.*:\s*$", prev_line):
                        findings.append(
                            ReviewFinding(
                                severity="medium",
                                category=self.category,
                                line_number=i,
                                issue=(
                                    "Nested loops may have O(n^2) or "
                                    "worse complexity"
                                ),
                                recommendation=(
                                    "Consider using set/dict lookups "
                                    "or optimized algorithms"
                                ),
                                code_snippet=line.strip(),
                            )
                        )
                        break

            # List concatenation in loop
            if re.search(r"\.append\(|list\s*\+\s*\[|\+=\s*\[", line):
                # Check if in a loop
                prev_lines = lines[max(0, i - 5) : i - 1]
                in_loop = any(
                    re.search(r"^\s+for\s+.*:\s*$", pl)
                    for pl in prev_lines
                )
                if in_loop and ("+=" in line or "= list +" in line):
                    findings.append(
                        ReviewFinding(
                            severity="low",
                            category=self.category,
                            line_number=i,
                            issue=(
                                "List concatenation in loop is "
                                "inefficient"
                            ),
                            recommendation=(
                                "Use list.append() or list "
                                "comprehension"
                            ),
                            code_snippet=line.strip(),
                        )
                    )

            # Global variable lookup in loop
            if "global " in line.lower():
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue=(
                            "Global variable access is slower than "
                            "local"
                        ),
                        recommendation=(
                            "Use local variables or function "
                            "parameters"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Inefficient string concatenation
            if re.search(
                r"str\s*\+=|string\s*\+=", line, re.IGNORECASE
            ):
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue=(
                            "String concatenation with += creates "
                            "new objects"
                        ),
                        recommendation=(
                            "Use ''.join() for multiple "
                            "concatenations"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Database queries in loop
            if re.search(r"\.execute\(|\.query\(|\.filter\(", line):
                prev_lines = lines[max(0, i - 5) : i - 1]
                in_loop = any(
                    re.search(r"^\s+for\s+.*:\s*$", pl)
                    for pl in prev_lines
                )
                if in_loop:
                    findings.append(
                        ReviewFinding(
                            severity="high",
                            category=self.category,
                            line_number=i,
                            issue=(
                                "Database query inside loop (N+1 "
                                "problem)"
                            ),
                            recommendation=(
                                "Batch queries or use joins/eager "
                                "loading"
                            ),
                            code_snippet=line.strip(),
                        )
                    )

            # Missing list comprehension opportunity
            pattern = (
                r"(\w+)\s*=\s*\[\]\s*\n\s*for\s+\w+\s+in\s+"
                r".*:\s*\n\s*\1\.append\("
            )
            context = "\n".join(lines[i : min(i + 3, len(lines))])
            if re.search(pattern, context):
                findings.append(
                    ReviewFinding(
                        severity="info",
                        category=self.category,
                        line_number=i,
                        issue=(
                            "Can use list comprehension for better "
                            "performance"
                        ),
                        recommendation=(
                            "Replace loop with list comprehension"
                        ),
                        code_snippet=line.strip(),
                    )
                )

        return findings

    def _llm_performance_analysis(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """Use LLM for deeper performance analysis."""
        system_prompt = """You are a performance optimization expert.
Analyze code for performance issues and optimization
opportunities.

Focus on:
- Algorithmic complexity (time and space)
- Unnecessary computations
- Caching opportunities
- Memory allocation patterns
- Database/IO optimization
- Data structure choices

Return findings in this format:
LINE X | SEVERITY | Issue description
RECOMMENDATION: Specific optimization

Example:
LINE 23 | MEDIUM | Loading entire dataset into memory
RECOMMENDATION: Use generator or streaming approach
"""

        code_preview = code[:3000]
        if len(code) > 3000:
            code_preview += "\n\n... (truncated for review) ..."

        user_prompt = f"""Review this Python code for performance:

FILE: {file_path}

```python
{code_preview}
```

Focus on algorithmic improvements and optimization
opportunities. Return 2-4 most impactful findings."""

        try:
            response = self.client.complete(
                prompt=user_prompt,
                system=system_prompt,
                temperature=0.3,
                max_tokens=1500,
            )

            return self._parse_llm_findings(response)
        except Exception as e:
            print(f"Warning: LLM analysis failed: {e}")
            return []

    def _parse_llm_findings(
        self, response: str
    ) -> List[ReviewFinding]:
        """Parse LLM response into structured findings."""
        findings = []
        lines = response.split("\n")

        current_line_num = None
        current_severity = None
        current_issue = None
        current_recommendation = None

        for line in lines:
            line = line.strip()

            match = re.match(
                r"LINE\s+(\d+)\s*\|\s*(\w+)\s*\|\s*(.+)",
                line,
                re.IGNORECASE,
            )
            if match:
                if current_issue:
                    findings.append(
                        ReviewFinding(
                            severity=current_severity.lower(),
                            category=self.category,
                            line_number=current_line_num,
                            issue=current_issue,
                            recommendation=(
                                current_recommendation
                                or "Optimize this code"
                            ),
                        )
                    )

                current_line_num = int(match.group(1))
                current_severity = match.group(2)
                current_issue = match.group(3)
                current_recommendation = None

            elif line.startswith("RECOMMENDATION:"):
                current_recommendation = line.replace(
                    "RECOMMENDATION:", ""
                ).strip()

        if current_issue:
            findings.append(
                ReviewFinding(
                    severity=current_severity.lower(),
                    category=self.category,
                    line_number=current_line_num,
                    issue=current_issue,
                    recommendation=(
                        current_recommendation or "Optimize this code"
                    ),
                )
            )

        return findings
