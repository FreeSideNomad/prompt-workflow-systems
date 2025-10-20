"""
Style Review Skill - Specialized code style analysis.

Focuses on:
- PEP 8 compliance
- Naming conventions
- Code organization
- Line length and formatting
- Import organization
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


class StyleReviewer:
    """Worker specializing in style review."""

    def __init__(self, client):
        self.client = client
        self.category = "style"

    def review(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """
        Perform style-focused code review.

        Args:
            code: Source code to review
            file_path: Path to the file being reviewed

        Returns:
            List of style findings
        """
        findings = []

        # Pattern-based PEP 8 checks
        findings.extend(self._detect_patterns(code))

        # LLM for style consistency
        findings.extend(self._llm_style_analysis(code, file_path))

        return findings

    def _detect_patterns(self, code: str) -> List[ReviewFinding]:
        """Detect style issues via pattern matching."""
        findings = []
        lines = code.split("\n")

        for i, line in enumerate(lines, 1):
            # Line too long (PEP 8: 79 chars)
            if len(line) > 79 and not line.strip().startswith("#"):
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue=(
                            f"Line exceeds 79 characters "
                            f"({len(line)} chars)"
                        ),
                        recommendation="Break line or simplify",
                        code_snippet=line[:60] + "...",
                    )
                )

            # Multiple statements on one line
            if ";" in line and not line.strip().startswith("#"):
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue="Multiple statements on single line",
                        recommendation=(
                            "Use separate lines for each statement"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Bad naming: single letter (except i, j, k in loops)
            # or ALL_CAPS for non-constants
            if re.search(r"^\s*(def|class)\s+([a-z])\s*[\(:]", line):
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue="Single-letter name not descriptive",
                        recommendation=(
                            "Use descriptive names (PEP 8)"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # CamelCase for functions (should be snake_case)
            match = re.match(r"^\s*def\s+([A-Z][a-zA-Z]+)\s*\(", line)
            if match:
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue=(
                            f"Function '{match.group(1)}' uses "
                            f"CamelCase"
                        ),
                        recommendation=(
                            "Use snake_case for functions (PEP 8)"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # snake_case for classes (should be CamelCase)
            match = re.match(
                r"^\s*class\s+([a-z][a-z_]+)\s*[\(:]", line
            )
            if match:
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue=(
                            f"Class '{match.group(1)}' uses "
                            f"snake_case"
                        ),
                        recommendation=(
                            "Use CamelCase for classes (PEP 8)"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Whitespace issues
            if re.search(r"\s+$", line):
                findings.append(
                    ReviewFinding(
                        severity="info",
                        category=self.category,
                        line_number=i,
                        issue="Trailing whitespace",
                        recommendation="Remove trailing spaces",
                        code_snippet="",
                    )
                )

            # Missing whitespace around operators
            if re.search(r"[a-zA-Z0-9_][+\-*/]=[a-zA-Z0-9_]", line):
                findings.append(
                    ReviewFinding(
                        severity="info",
                        category=self.category,
                        line_number=i,
                        issue="Missing spaces around operator",
                        recommendation=(
                            "Add spaces: 'a += b' not 'a+=b'"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Comparison to True/False/None
            if re.search(
                r"==\s*(True|False|None)\b|"
                r"\b(True|False|None)\s*==",
                line,
            ):
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i,
                        issue="Explicit comparison to True/False/None",
                        recommendation=(
                            "Use 'if x:' or 'if x is None:'"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Bare except
            if re.match(r"^\s*except\s*:\s*$", line):
                findings.append(
                    ReviewFinding(
                        severity="medium",
                        category=self.category,
                        line_number=i,
                        issue="Bare 'except:' catches all exceptions",
                        recommendation=(
                            "Specify exception types to catch"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # TODO/FIXME/HACK comments
            if re.search(
                r"#\s*(TODO|FIXME|HACK|XXX)", line, re.IGNORECASE
            ):
                findings.append(
                    ReviewFinding(
                        severity="info",
                        category=self.category,
                        line_number=i,
                        issue="TODO/FIXME comment found",
                        recommendation="Address or track in issue system",
                        code_snippet=line.strip(),
                    )
                )

        return findings

    def _llm_style_analysis(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """Use LLM for style consistency analysis."""
        system_prompt = """You are a Python code style expert.
Review code for style consistency and best practices.

Focus on:
- Overall code organization and structure
- Naming consistency
- Function/class size and complexity
- Import organization
- Documentation placement
- Code readability

Return findings in this format:
LINE X | SEVERITY | Issue description
RECOMMENDATION: Specific improvement

Focus on substantive style issues, not minor formatting.
"""

        code_preview = code[:3000]
        if len(code) > 3000:
            code_preview += "\n\n... (truncated for review) ..."

        user_prompt = f"""Review this Python code for style:

FILE: {file_path}

```python
{code_preview}
```

Focus on code organization and readability.
Return 2-3 most important findings."""

        try:
            response = self.client.complete(
                prompt=user_prompt,
                system=system_prompt,
                temperature=0.3,
                max_tokens=1200,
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
                                or "Improve code style"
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
                        current_recommendation or "Improve code style"
                    ),
                )
            )

        return findings
