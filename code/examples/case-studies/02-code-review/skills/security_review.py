"""
Security Review Skill - Specialized security analysis.

Focuses on:
- SQL injection vulnerabilities
- Command injection risks
- Hardcoded secrets/credentials
- Input validation issues
- Authentication/authorization flaws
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


class SecurityReviewer:
    """Worker specializing in security review."""

    def __init__(self, client):
        self.client = client
        self.category = "security"

    def review(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """
        Perform security-focused code review.

        Args:
            code: Source code to review
            file_path: Path to the file being reviewed

        Returns:
            List of security findings
        """
        findings = []

        # First: Pattern-based detection (fast)
        findings.extend(self._detect_patterns(code))

        # Second: LLM-based analysis (thorough)
        findings.extend(self._llm_security_analysis(code, file_path))

        return findings

    def _detect_patterns(self, code: str) -> List[ReviewFinding]:
        """Detect security issues using pattern matching."""
        findings = []
        lines = code.split("\n")

        for i, line in enumerate(lines, 1):
            # SQL injection risk
            if re.search(
                r"execute\s*\([^)]*[+%]|"
                r"cursor\.execute\s*\([^)]*[+%]",
                line,
                re.IGNORECASE,
            ):
                findings.append(
                    ReviewFinding(
                        severity="high",
                        category=self.category,
                        line_number=i,
                        issue="Possible SQL injection via string "
                        "concatenation",
                        recommendation=(
                            "Use parameterized queries with ? or "
                            "%s placeholders"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Command injection risk
            if re.search(
                r"os\.system\(|subprocess\.call\(|"
                r"subprocess\.run\([^)]*shell\s*=\s*True",
                line,
            ):
                findings.append(
                    ReviewFinding(
                        severity="high",
                        category=self.category,
                        line_number=i,
                        issue="Command injection risk with shell=True",
                        recommendation=(
                            "Avoid shell=True, use argument list, "
                            "validate input"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Hardcoded secrets
            secret_patterns = [
                r'password\s*=\s*["\'][^"\']{3,}["\']',
                r'api[_-]?key\s*=\s*["\'][^"\']{10,}["\']',
                r'secret\s*=\s*["\'][^"\']{3,}["\']',
                r'token\s*=\s*["\'][^"\']{10,}["\']',
            ]

            for pattern in secret_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    findings.append(
                        ReviewFinding(
                            severity="critical",
                            category=self.category,
                            line_number=i,
                            issue=(
                                "Hardcoded credentials/secrets found"
                            ),
                            recommendation=(
                                "Use environment variables or "
                                "secure vault"
                            ),
                            code_snippet=line.strip(),
                        )
                    )

            # Insecure deserialization
            if "pickle.loads(" in line or "yaml.load(" in line:
                findings.append(
                    ReviewFinding(
                        severity="high",
                        category=self.category,
                        line_number=i,
                        issue=(
                            "Unsafe deserialization can lead to "
                            "code execution"
                        ),
                        recommendation=(
                            "Use json or yaml.safe_load() instead"
                        ),
                        code_snippet=line.strip(),
                    )
                )

            # Weak cryptography
            if "hashlib.md5(" in line or "hashlib.sha1(" in line:
                findings.append(
                    ReviewFinding(
                        severity="medium",
                        category=self.category,
                        line_number=i,
                        issue="Weak cryptographic hash function",
                        recommendation=(
                            "Use SHA-256 or stronger algorithms"
                        ),
                        code_snippet=line.strip(),
                    )
                )

        return findings

    def _llm_security_analysis(
        self, code: str, file_path: str
    ) -> List[ReviewFinding]:
        """Use LLM for deeper security analysis."""
        system_prompt = """You are a security code review expert.
Analyze code for security vulnerabilities.

Focus on:
- Input validation and sanitization
- Authentication and authorization
- Cryptography and data protection
- API security
- Error handling that might leak information
- Race conditions and concurrency issues

Return findings in this format:
LINE X | SEVERITY | Issue description
RECOMMENDATION: Specific fix

Example:
LINE 45 | HIGH | Missing input validation on user_id
RECOMMENDATION: Add type checking and range validation
"""

        # Limit code size for LLM
        code_preview = code[:3000]
        if len(code) > 3000:
            code_preview += "\n\n... (truncated for review) ..."

        user_prompt = f"""Review this Python code for security:

FILE: {file_path}

```python
{code_preview}
```

Focus on issues not covered by static analysis.
Return 3-5 most important findings."""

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

            # Match finding line
            match = re.match(
                r"LINE\s+(\d+)\s*\|\s*(\w+)\s*\|\s*(.+)",
                line,
                re.IGNORECASE,
            )
            if match:
                # Save previous finding if exists
                if current_issue:
                    findings.append(
                        ReviewFinding(
                            severity=current_severity.lower(),
                            category=self.category,
                            line_number=current_line_num,
                            issue=current_issue,
                            recommendation=(
                                current_recommendation
                                or "Review and fix this issue"
                            ),
                        )
                    )

                current_line_num = int(match.group(1))
                current_severity = match.group(2)
                current_issue = match.group(3)
                current_recommendation = None

            # Match recommendation
            elif line.startswith("RECOMMENDATION:"):
                current_recommendation = line.replace(
                    "RECOMMENDATION:", ""
                ).strip()

        # Save last finding
        if current_issue:
            findings.append(
                ReviewFinding(
                    severity=current_severity.lower(),
                    category=self.category,
                    line_number=current_line_num,
                    issue=current_issue,
                    recommendation=(
                        current_recommendation
                        or "Review and fix this issue"
                    ),
                )
            )

        return findings
