"""
Documentation Review Skill - Specialized documentation analysis.

Focuses on:
- Docstring presence and quality
- Comment clarity and necessity
- API documentation completeness
- Code self-documentation
- Type hints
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


class DocumentationReviewer:
    """Worker specializing in documentation review."""

    def __init__(self, client):
        self.client = client
        self.category = "documentation"

    def review(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """
        Perform documentation-focused code review.

        Args:
            code: Source code to review
            file_path: Path to the file being reviewed

        Returns:
            List of documentation findings
        """
        findings = []

        # Pattern-based checks
        findings.extend(self._detect_patterns(code))

        # LLM for documentation quality
        findings.extend(
            self._llm_documentation_analysis(code, file_path)
        )

        return findings

    def _detect_patterns(self, code: str) -> List[ReviewFinding]:
        """Detect documentation issues via patterns."""
        findings = []
        lines = code.split("\n")

        i = 0
        while i < len(lines):
            line = lines[i]

            # Check for functions/classes without docstrings
            func_match = re.match(r"^\s*(def|class)\s+(\w+)", line)

            if func_match:
                func_type = func_match.group(1)
                func_name = func_match.group(2)

                # Skip private/dunder methods except __init__
                if (
                    func_name.startswith("_")
                    and func_name != "__init__"
                    and not func_name.startswith("__")
                ):
                    i += 1
                    continue

                # Look for docstring in next few lines
                has_docstring = False
                for j in range(i + 1, min(i + 4, len(lines))):
                    if '"""' in lines[j] or "'''" in lines[j]:
                        has_docstring = True
                        break

                if not has_docstring and func_type == "def":
                    # Determine severity based on function
                    severity = "low"
                    if func_name.startswith("__") or (
                        len(lines) > i + 5
                    ):
                        severity = "medium"

                    findings.append(
                        ReviewFinding(
                            severity=severity,
                            category=self.category,
                            line_number=i + 1,
                            issue=(
                                f"Function '{func_name}' missing "
                                f"docstring"
                            ),
                            recommendation=(
                                "Add docstring with description, "
                                "args, returns"
                            ),
                            code_snippet=line.strip(),
                        )
                    )

                elif not has_docstring and func_type == "class":
                    findings.append(
                        ReviewFinding(
                            severity="medium",
                            category=self.category,
                            line_number=i + 1,
                            issue=(
                                f"Class '{func_name}' missing "
                                f"docstring"
                            ),
                            recommendation=(
                                "Add class docstring explaining "
                                "purpose"
                            ),
                            code_snippet=line.strip(),
                        )
                    )

            # Check for missing type hints in functions
            if re.match(r"^\s*def\s+\w+\s*\(", line):
                # Check if has type hints
                if "->" not in line and (
                    i + 1 < len(lines) and "->" not in lines[i + 1]
                ):
                    # Exclude __init__ and simple functions
                    func_name = re.search(r"def\s+(\w+)", line).group(
                        1
                    )
                    if func_name != "__init__":
                        findings.append(
                            ReviewFinding(
                                severity="info",
                                category=self.category,
                                line_number=i + 1,
                                issue="Missing return type hint",
                                recommendation=(
                                    "Add return type hint for better "
                                    "IDE support"
                                ),
                                code_snippet=line.strip(),
                            )
                        )

            # Commented-out code
            if re.match(r"^\s*#\s*(def|class|if|for|while)", line):
                findings.append(
                    ReviewFinding(
                        severity="low",
                        category=self.category,
                        line_number=i + 1,
                        issue="Commented-out code found",
                        recommendation=(
                            "Remove or explain why it's preserved"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Very long comments (might need restructuring)
            if line.strip().startswith("#"):
                comment_text = line.strip()[1:].strip()
                if len(comment_text) > 100:
                    findings.append(
                        ReviewFinding(
                            severity="info",
                            category=self.category,
                            line_number=i + 1,
                            issue="Very long comment",
                            recommendation=(
                                "Consider breaking into multiple "
                                "lines or docstring"
                            ),
                            code_snippet=comment_text[:60] + "...",
                        )
                    )

            i += 1

        return findings

    def _llm_documentation_analysis(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """Use LLM for documentation quality analysis."""
        system_prompt = """You are a code documentation expert.
Analyze code documentation quality and completeness.

Focus on:
- Docstring clarity and completeness
- Comments that explain "why" not "what"
- Missing documentation for complex logic
- Public API documentation
- Parameter and return value documentation

Return findings in this format:
LINE X | SEVERITY | Issue description
RECOMMENDATION: Specific improvement

Example:
LINE 15 | MEDIUM | Complex algorithm lacks explanation
RECOMMENDATION: Add docstring explaining the approach
"""

        code_preview = code[:3000]
        if len(code) > 3000:
            code_preview += "\n\n... (truncated for review) ..."

        user_prompt = f"""Review this Python code documentation:

FILE: {file_path}

```python
{code_preview}
```

Focus on documentation completeness and quality.
Return 2-4 most important findings."""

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
                                or "Improve documentation"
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
                        current_recommendation
                        or "Improve documentation"
                    ),
                )
            )

        return findings
