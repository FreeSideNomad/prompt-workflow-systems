#!/usr/bin/env python3
"""
Guide Critic: Automated quality checks for the master guide.

Usage:
    python guide_critic.py [path/to/guide.md]
"""

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

@dataclass
class Issue:
    """Represents a quality issue found in the guide."""
    line: int
    category: str
    severity: str  # "critical", "warning", "info"
    description: str
    context: str = ""

@dataclass
class CodeBlock:
    """Represents a code block in the guide."""
    start_line: int
    end_line: int
    language: str
    content: str
    line_count: int

    @property
    def reading_time_seconds(self) -> float:
        """Estimate reading time at 10 lines/minute."""
        return (self.line_count / 10.0) * 60.0

@dataclass
class SectionStats:
    """Statistics for a section."""
    name: str
    start_line: int
    code_lines: int = 0
    prose_lines: int = 0
    code_blocks: List[CodeBlock] = field(default_factory=list)

    @property
    def total_lines(self) -> int:
        return self.code_lines + self.prose_lines

    @property
    def code_percent(self) -> float:
        if self.total_lines == 0:
            return 0.0
        return (self.code_lines / self.total_lines) * 100

    @property
    def prose_percent(self) -> float:
        return 100.0 - self.code_percent


def extract_sections(lines: List[str]) -> Dict[str, Tuple[int, int]]:
    """Extract section names and their line ranges."""
    sections = {}
    current_section = None
    section_start = 0

    for i, line in enumerate(lines, 1):
        # Match markdown headers (# or ##)
        if match := re.match(r'^(#{1,2})\s+(.+)$', line):
            if current_section:
                sections[current_section] = (section_start, i - 1)
            current_section = match.group(2).strip()
            section_start = i

    # Close last section
    if current_section:
        sections[current_section] = (section_start, len(lines))

    return sections


def find_code_blocks(content: str) -> List[CodeBlock]:
    """Find all code blocks with their metadata."""
    blocks = []
    lines = content.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i]
        # Match code block start with optional language
        if match := re.match(r'^```(\w*)$', line):
            language = match.group(1) or "none"
            start_line = i + 1
            block_lines = []
            i += 1

            # Find the closing ```
            while i < len(lines):
                if lines[i].strip() == '```':
                    end_line = i + 1
                    blocks.append(CodeBlock(
                        start_line=start_line,
                        end_line=end_line,
                        language=language,
                        content='\n'.join(block_lines),
                        line_count=len(block_lines)
                    ))
                    break
                block_lines.append(lines[i])
                i += 1
        i += 1

    return blocks


def analyze_code_blocks(content: str) -> Dict:
    """Analyze code blocks for length and formatting."""
    blocks = find_code_blocks(content)

    stats = {
        'total_blocks': len(blocks),
        'blocks_over_100': sum(1 for b in blocks if b.line_count > 100),
        'blocks_over_200': sum(1 for b in blocks if b.line_count > 200),
        'blocks_over_60s': sum(1 for b in blocks if b.reading_time_seconds > 60),
        'blocks_without_language': sum(1 for b in blocks if b.language == "none"),
        'total_code_lines': sum(b.line_count for b in blocks),
        'avg_block_length': sum(b.line_count for b in blocks) / len(blocks) if blocks else 0,
        'blocks': blocks
    }

    return stats


def check_structural_issues(lines: List[str]) -> List[Issue]:
    """Check for structural problems in the guide."""
    issues = []

    in_code_block = False
    code_block_start = 0

    for i, line in enumerate(lines, 1):
        # Check for placeholders
        if "[Full section content" in line:
            issues.append(Issue(
                line=i,
                category="Structure",
                severity="critical",
                description="Placeholder section found",
                context=line.strip()[:80]
            ))

        # Check for meta-content
        if re.match(r'^\*(?:Section draft|Word count|Status):', line):
            issues.append(Issue(
                line=i,
                category="Structure",
                severity="warning",
                description="Meta-content found (draft markers)",
                context=line.strip()[:80]
            ))

        # Track code blocks for balance checking
        if line.strip().startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_block_start = i
            else:
                in_code_block = False

    # Check for unbalanced code blocks
    if in_code_block:
        issues.append(Issue(
            line=code_block_start,
            category="Structure",
            severity="critical",
            description="Unbalanced code block (missing closing ```)",
            context=f"Code block starting at line {code_block_start}"
        ))

    return issues


def calculate_section_stats(content: str, sections: Dict[str, Tuple[int, int]]) -> Dict[str, SectionStats]:
    """Calculate code-to-prose ratio for each section."""
    lines = content.split('\n')
    all_blocks = find_code_blocks(content)
    section_stats = {}

    for section_name, (start, end) in sections.items():
        stats = SectionStats(name=section_name, start_line=start)

        # Find code blocks in this section
        section_blocks = [b for b in all_blocks if start <= b.start_line <= end]
        stats.code_blocks = section_blocks
        stats.code_lines = sum(b.line_count for b in section_blocks)

        # Count prose lines (non-empty, non-header, non-code)
        in_code = False
        for i in range(start - 1, min(end, len(lines))):
            line = lines[i]

            if line.strip().startswith('```'):
                in_code = not in_code
                continue

            if not in_code and line.strip() and not line.strip().startswith('#'):
                stats.prose_lines += 1

        section_stats[section_name] = stats

    return section_stats


def check_code_prose_ratio(section_stats: Dict[str, SectionStats]) -> List[Issue]:
    """Flag sections with poor code-to-prose ratios."""
    issues = []

    for section_name, stats in section_stats.items():
        if stats.total_lines == 0:
            continue

        # Flag sections >80% code
        if stats.code_percent > 80:
            issues.append(Issue(
                line=stats.start_line,
                category="Code-Prose Ratio",
                severity="warning",
                description=f"Section '{section_name}' is {stats.code_percent:.1f}% code (target: 40-50%)",
                context=f"{stats.code_lines} code lines, {stats.prose_lines} prose lines"
            ))

        # Flag sections >90% code (critical)
        if stats.code_percent > 90:
            issues.append(Issue(
                line=stats.start_line,
                category="Code-Prose Ratio",
                severity="critical",
                description=f"Section '{section_name}' is {stats.code_percent:.1f}% code (critically high)",
                context=f"{stats.code_lines} code lines, {stats.prose_lines} prose lines"
            ))

        # Info: sections meeting target
        if 40 <= stats.code_percent <= 60:
            issues.append(Issue(
                line=stats.start_line,
                category="Code-Prose Ratio",
                severity="info",
                description=f"Section '{section_name}' has good balance ({stats.code_percent:.1f}% code)",
                context=f"{stats.code_lines} code lines, {stats.prose_lines} prose lines"
            ))

    return issues


def check_code_block_length(code_stats: Dict) -> List[Issue]:
    """Flag code blocks that are too long."""
    issues = []

    for block in code_stats['blocks']:
        # Flag blocks >100 lines
        if block.line_count > 100:
            severity = "critical" if block.line_count > 200 else "warning"
            issues.append(Issue(
                line=block.start_line,
                category="Code Block Length",
                severity=severity,
                description=f"Code block with {block.line_count} lines (reading time: {block.reading_time_seconds:.0f}s)",
                context=f"Language: {block.language}, Lines: {block.line_count}"
            ))

        # Flag blocks requiring >60 seconds to read
        if block.reading_time_seconds > 60:
            issues.append(Issue(
                line=block.start_line,
                category="30-60 Second Rule",
                severity="warning",
                description=f"Code block exceeds 60-second rule ({block.reading_time_seconds:.0f}s to read)",
                context=f"{block.line_count} lines at 10 lines/minute"
            ))

        # Flag missing language specifiers
        if block.language == "none":
            issues.append(Issue(
                line=block.start_line,
                category="Code Formatting",
                severity="warning",
                description="Code block without language specifier",
                context="Add language after opening ``` for syntax highlighting"
            ))

    return issues


def check_references(guide_path: Path, content: str) -> List[Issue]:
    """Verify all code references point to real files."""
    issues = []
    base_dir = guide_path.parent.parent  # Go up from research/ to project root

    # Pattern for file references in markdown
    # Matches: code/foo/bar.py, ../code/foo/bar.py, /absolute/path/file.py
    patterns = [
        r'`([^`]+\.(?:py|js|ts|java|cpp|c|h|go|rs|rb|php|sh))`',  # Inline code with file extensions
        r'\[([^\]]+\.(?:py|js|ts|java|cpp|c|h|go|rs|rb|php|sh))\]',  # Markdown links
        r'(?:File:|See:|From:)\s*`?([^`\s]+\.(?:py|js|ts|java|cpp|c|h|go|rs|rb|php|sh))`?',  # Explicit references
    ]

    lines = content.split('\n')
    found_refs = set()

    for i, line in enumerate(lines, 1):
        for pattern in patterns:
            for match in re.finditer(pattern, line):
                file_ref = match.group(1)

                # Skip if already checked
                if file_ref in found_refs:
                    continue
                found_refs.add(file_ref)

                # Try to resolve the path
                possible_paths = [
                    base_dir / file_ref,
                    base_dir / file_ref.lstrip('/'),
                    guide_path.parent / file_ref,
                ]

                # Check if any path exists
                if not any(p.exists() for p in possible_paths):
                    issues.append(Issue(
                        line=i,
                        category="References",
                        severity="warning",
                        description=f"Referenced file may not exist: {file_ref}",
                        context=line.strip()[:80]
                    ))

    # Info: total references found
    if found_refs:
        issues.append(Issue(
            line=0,
            category="References",
            severity="info",
            description=f"Found {len(found_refs)} unique file references",
            context=", ".join(list(found_refs)[:5]) + ("..." if len(found_refs) > 5 else "")
        ))

    return issues


def check_code_consistency(guide_path: Path, content: str, code_stats: Dict) -> List[Issue]:
    """
    Check if code examples in guide match actual repository code.

    Detects inconsistencies like:
    - Using 'import anthropic' in guide vs 'PromptClient' in repo
    - Different function signatures
    - Different patterns/practices
    """
    issues = []
    base_dir = guide_path.parent.parent  # Go up from research/ to project root
    code_dir = base_dir / "code" / "examples"

    if not code_dir.exists():
        issues.append(Issue(
            line=0,
            category="Code Consistency",
            severity="warning",
            description="Could not find code/examples directory for consistency checking",
            context=str(code_dir)
        ))
        return issues

    # Patterns to detect in guide code blocks
    guide_patterns = {
        'anthropic_import': r'import anthropic\b',
        'anthropic_client': r'anthropic\.(?:Anthropic|Client)\(',
        'openai_import': r'import openai\b',
        'openai_client': r'openai\.(?:OpenAI|Client)\(',
        'direct_api_call': r'client\.messages\.create\(',
    }

    # Scan guide code blocks for problematic patterns
    found_guide_patterns = defaultdict(list)

    for block in code_stats['blocks']:
        if block.language not in ['python', 'py', '']:
            continue

        content_lower = block.content

        for pattern_name, pattern_regex in guide_patterns.items():
            if re.search(pattern_regex, content_lower):
                found_guide_patterns[pattern_name].append(block)

    # Check if repository uses PromptClient abstraction
    repo_uses_prompt_client = False
    prompt_client_files = list(code_dir.glob("**/prompt_client.py"))

    if prompt_client_files:
        repo_uses_prompt_client = True

    # Report inconsistencies
    if repo_uses_prompt_client:
        # Repository uses PromptClient abstraction
        if found_guide_patterns['anthropic_import'] or found_guide_patterns['anthropic_client']:
            issues.append(Issue(
                line=0,
                category="Code Consistency",
                severity="critical",
                description=f"Guide uses 'import anthropic' in {len(found_guide_patterns['anthropic_import']) + len(found_guide_patterns['anthropic_client'])} blocks, but repo uses PromptClient abstraction",
                context="All guide examples should use PromptClient for consistency"
            ))

            # List specific blocks
            for block in found_guide_patterns['anthropic_import'][:3]:  # Show first 3
                issues.append(Issue(
                    line=block.start_line,
                    category="Code Consistency",
                    severity="warning",
                    description="Code block uses 'import anthropic' instead of PromptClient",
                    context=f"Line {block.start_line}: Should use 'from prompt_client import PromptClient'"
                ))

        if found_guide_patterns['openai_import'] or found_guide_patterns['openai_client']:
            issues.append(Issue(
                line=0,
                category="Code Consistency",
                severity="critical",
                description=f"Guide uses 'import openai' in {len(found_guide_patterns['openai_import']) + len(found_guide_patterns['openai_client'])} blocks, but repo uses PromptClient abstraction",
                context="All guide examples should use PromptClient for consistency"
            ))

        if found_guide_patterns['direct_api_call']:
            issues.append(Issue(
                line=0,
                category="Code Consistency",
                severity="warning",
                description=f"Guide uses direct API calls (client.messages.create) in {len(found_guide_patterns['direct_api_call'])} blocks",
                context="Consider using PromptClient.call() for consistency with repo code"
            ))

    # Check if guide references match actual file patterns
    # Scan for code references like "Full implementation: code/examples/XX/file.py"
    ref_pattern = r'(?:Full implementation|See|Example):.*?`(code/examples/[^`]+\.py)`'

    referenced_files = set()
    lines = content.split('\n')

    for i, line in enumerate(lines, 1):
        for match in re.finditer(ref_pattern, line):
            file_path = match.group(1)
            referenced_files.add((i, file_path))

    # For each referenced file, check if code style matches
    mismatches = []

    for line_num, file_ref in referenced_files:
        file_path = base_dir / file_ref

        if not file_path.exists():
            continue  # Already caught by check_references

        try:
            repo_code = file_path.read_text(encoding='utf-8')

            # Check if repo file uses PromptClient
            uses_prompt_client = 'PromptClient' in repo_code or 'prompt_client' in repo_code
            uses_anthropic = 'import anthropic' in repo_code and not uses_prompt_client
            uses_openai = 'import openai' in repo_code and not uses_prompt_client

            if uses_prompt_client:
                # Good! Check if guide examples in same section also use it
                # Find code blocks near this reference (within 50 lines)
                nearby_blocks = [b for b in code_stats['blocks']
                               if abs(b.start_line - line_num) < 50 and b.language in ['python', 'py', '']]

                for block in nearby_blocks:
                    if 'import anthropic' in block.content and 'PromptClient' not in block.content:
                        mismatches.append({
                            'line': block.start_line,
                            'issue': 'Guide example uses "import anthropic" but referenced file uses PromptClient',
                            'file_ref': file_ref
                        })

                    if 'import openai' in block.content and 'PromptClient' not in block.content:
                        mismatches.append({
                            'line': block.start_line,
                            'issue': 'Guide example uses "import openai" but referenced file uses PromptClient',
                            'file_ref': file_ref
                        })

        except Exception as e:
            # Skip files that can't be read
            continue

    # Report mismatches
    for mismatch in mismatches[:10]:  # Limit to first 10
        issues.append(Issue(
            line=mismatch['line'],
            category="Code Consistency",
            severity="warning",
            description=mismatch['issue'],
            context=f"Referenced file: {mismatch['file_ref']}"
        ))

    # Summary
    if repo_uses_prompt_client:
        issues.append(Issue(
            line=0,
            category="Code Consistency",
            severity="info",
            description=f"Repository uses PromptClient abstraction ({len(prompt_client_files)} files found)",
            context="All guide examples should match this pattern for consistency"
        ))

    return issues


def check_prose_quality(content: str, code_stats: Dict) -> List[Issue]:
    """Basic prose quality checks."""
    issues = []
    lines = content.split('\n')

    # Track prose between code blocks
    blocks = sorted(code_stats['blocks'], key=lambda b: b.start_line)

    for i in range(len(blocks) - 1):
        current_block = blocks[i]
        next_block = blocks[i + 1]

        # Extract prose between blocks
        prose_lines = []
        for line_num in range(current_block.end_line, next_block.start_line):
            if line_num < len(lines):
                line = lines[line_num].strip()
                if line and not line.startswith('#'):
                    prose_lines.append(line)

        # Count words in prose
        prose_text = ' '.join(prose_lines)
        word_count = len(prose_text.split())

        # Flag if <50 words between code blocks
        if word_count < 50 and prose_lines:
            issues.append(Issue(
                line=current_block.end_line + 1,
                category="Prose Quality",
                severity="warning",
                description=f"Only {word_count} words between code blocks (target: 50+)",
                context=f"Between lines {current_block.end_line} and {next_block.start_line}"
            ))

    # Check for very short paragraphs
    paragraph_start = 0
    current_paragraph = []

    for i, line in enumerate(lines, 1):
        stripped = line.strip()

        # Skip code blocks
        if stripped.startswith('```') or stripped.startswith('#'):
            if current_paragraph:
                words = ' '.join(current_paragraph).split()
                if len(words) < 20 and len(words) > 0:
                    issues.append(Issue(
                        line=paragraph_start,
                        category="Prose Quality",
                        severity="info",
                        description=f"Very short paragraph ({len(words)} words)",
                        context=' '.join(words)[:80]
                    ))
                current_paragraph = []
            continue

        if stripped:
            if not current_paragraph:
                paragraph_start = i
            current_paragraph.append(stripped)
        else:
            if current_paragraph:
                words = ' '.join(current_paragraph).split()
                if len(words) < 20:
                    issues.append(Issue(
                        line=paragraph_start,
                        category="Prose Quality",
                        severity="info",
                        description=f"Very short paragraph ({len(words)} words)",
                        context=' '.join(words)[:80]
                    ))
                current_paragraph = []

    return issues


def calculate_quality_score(issues: List[Issue], stats: Dict) -> Tuple[float, str]:
    """Calculate overall quality score (0-100) and assessment."""
    # Deduct points for issues
    score = 100.0

    for issue in issues:
        if issue.severity == "critical":
            score -= 10
        elif issue.severity == "warning":
            score -= 3
        # Info issues don't deduct points

    # Bonus for good practices
    good_ratio_count = sum(1 for i in issues if i.category == "Code-Prose Ratio" and i.severity == "info")
    score += good_ratio_count * 2

    # Clamp to 0-100
    score = max(0, min(100, score))

    # Assessment
    if score >= 90:
        assessment = "EXCELLENT"
    elif score >= 75:
        assessment = "GOOD"
    elif score >= 60:
        assessment = "FAIR"
    elif score >= 40:
        assessment = "NEEDS IMPROVEMENT"
    else:
        assessment = "POOR"

    return score, assessment


def generate_report(issues: List[Issue], stats: Dict, section_stats: Dict[str, SectionStats], quality_score: float, assessment: str) -> str:
    """Generate markdown report."""
    # Group issues by category and severity
    by_category = defaultdict(list)
    by_severity = defaultdict(list)

    for issue in issues:
        by_category[issue.category].append(issue)
        by_severity[issue.severity].append(issue)

    report = ["# Guide Quality Report\n"]

    # Executive Summary
    report.append("## Executive Summary\n")
    report.append(f"**Overall Quality Score:** {quality_score:.1f}/100 ({assessment})\n")
    report.append(f"**Total Issues:** {len(issues)}\n")
    report.append(f"- Critical: {len(by_severity['critical'])}")
    report.append(f"- Warnings: {len(by_severity['warning'])}")
    report.append(f"- Info: {len(by_severity['info'])}\n")

    # Code Statistics
    report.append("## Code Block Statistics\n")
    report.append(f"- Total code blocks: {stats['total_blocks']}")
    report.append(f"- Blocks >100 lines: {stats['blocks_over_100']}")
    report.append(f"- Blocks >200 lines: {stats['blocks_over_200']} (critical)")
    report.append(f"- Blocks >60s reading time: {stats['blocks_over_60s']}")
    report.append(f"- Blocks without language: {stats['blocks_without_language']}")
    report.append(f"- Total code lines: {stats['total_code_lines']}")
    report.append(f"- Average block length: {stats['avg_block_length']:.1f} lines\n")

    # Section Analysis
    report.append("## Section Analysis\n")
    report.append("| Section | Code % | Prose % | Code Lines | Prose Lines | Blocks | Status |")
    report.append("|---------|--------|---------|------------|-------------|--------|--------|")

    for name, s_stats in section_stats.items():
        if s_stats.total_lines == 0:
            continue

        status = "Good" if 40 <= s_stats.code_percent <= 60 else "Review"
        if s_stats.code_percent > 80:
            status = "**High Code**"

        report.append(f"| {name[:40]} | {s_stats.code_percent:.1f}% | {s_stats.prose_percent:.1f}% | "
                     f"{s_stats.code_lines} | {s_stats.prose_lines} | {len(s_stats.code_blocks)} | {status} |")

    report.append("")

    # Detailed Findings
    report.append("## Detailed Findings\n")

    # Critical issues first
    if by_severity['critical']:
        report.append("### Critical Issues\n")
        for issue in sorted(by_severity['critical'], key=lambda x: x.line):
            report.append(f"**Line {issue.line}** [{issue.category}]: {issue.description}")
            if issue.context:
                report.append(f"  - Context: `{issue.context}`")
        report.append("")

    # Then warnings
    if by_severity['warning']:
        report.append("### Warnings\n")
        for issue in sorted(by_severity['warning'], key=lambda x: x.line):
            report.append(f"**Line {issue.line}** [{issue.category}]: {issue.description}")
            if issue.context:
                report.append(f"  - Context: `{issue.context}`")
        report.append("")

    # Category breakdown
    report.append("## Issues by Category\n")
    for category in sorted(by_category.keys()):
        cat_issues = by_category[category]
        critical = sum(1 for i in cat_issues if i.severity == "critical")
        warnings = sum(1 for i in cat_issues if i.severity == "warning")
        info = sum(1 for i in cat_issues if i.severity == "info")

        report.append(f"### {category}")
        report.append(f"- Total: {len(cat_issues)} (Critical: {critical}, Warnings: {warnings}, Info: {info})\n")

    # Prioritized Fix List
    report.append("## Prioritized Fix List\n")
    report.append("1. **Fix critical structural issues** (placeholders, unbalanced code blocks)")
    report.append("2. **Fix code consistency issues** (guide examples should match repository code patterns)")
    report.append("3. **Break up large code blocks** (>200 lines)")
    report.append("4. **Add prose to code-heavy sections** (>80% code)")
    report.append("5. **Add language specifiers to code blocks**")
    report.append("6. **Verify file references**")
    report.append("7. **Add transitions between code blocks** (<50 words)")
    report.append("8. **Expand short paragraphs** (<20 words)\n")

    # Positive findings
    good_sections = [name for name, s in section_stats.items() if 40 <= s.code_percent <= 60]
    if good_sections:
        report.append("## Sections with Good Balance\n")
        for section in good_sections[:10]:
            report.append(f"- {section}")
        report.append("")

    return '\n'.join(report)


def main(guide_path: str):
    """Run all quality checks and generate report."""
    path = Path(guide_path)

    if not path.exists():
        print(f"Error: File not found: {guide_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Analyzing guide: {path.name}")
    print("=" * 60)

    # Load guide
    content = path.read_text(encoding='utf-8')
    lines = content.split('\n')

    # Extract sections
    sections = extract_sections(lines)
    print(f"Found {len(sections)} sections")

    # Run all checks
    print("Running quality checks...")

    all_issues = []

    # 1. Structural issues
    print("  - Checking structural issues...")
    all_issues.extend(check_structural_issues(lines))

    # 2. Code block analysis
    print("  - Analyzing code blocks...")
    code_stats = analyze_code_blocks(content)
    all_issues.extend(check_code_block_length(code_stats))

    # 3. Section statistics
    print("  - Calculating section statistics...")
    section_stats = calculate_section_stats(content, sections)
    all_issues.extend(check_code_prose_ratio(section_stats))

    # 4. References
    print("  - Checking references...")
    all_issues.extend(check_references(path, content))

    # 5. Prose quality
    print("  - Checking prose quality...")
    all_issues.extend(check_prose_quality(content, code_stats))

    # 6. Code consistency with repository
    print("  - Checking code consistency with repository...")
    all_issues.extend(check_code_consistency(path, content, code_stats))

    # Calculate quality score
    quality_score, assessment = calculate_quality_score(all_issues, code_stats)

    # Generate report
    report = generate_report(all_issues, code_stats, section_stats, quality_score, assessment)

    # Save report
    report_path = path.parent / f"{path.stem}_quality_report.md"
    report_path.write_text(report, encoding='utf-8')

    # Print summary
    print("\n" + "=" * 60)
    print("QUALITY ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"\nOverall Quality Score: {quality_score:.1f}/100 ({assessment})")
    print(f"\nTotal Issues Found: {len(all_issues)}")

    critical = sum(1 for i in all_issues if i.severity == "critical")
    warnings = sum(1 for i in all_issues if i.severity == "warning")
    info = sum(1 for i in all_issues if i.severity == "info")

    print(f"  - Critical: {critical}")
    print(f"  - Warnings: {warnings}")
    print(f"  - Info: {info}")

    print(f"\nReport saved to: {report_path}")

    # Print report content
    print("\n" + "=" * 60)
    print("FULL REPORT")
    print("=" * 60)
    print(report)

    # Exit with error code if critical issues found
    if critical > 0:
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python guide_critic.py [path/to/guide.md]")
        print("\nExample:")
        print("  python guide_critic.py research/04-assembled-guide-MASTER.md")
        sys.exit(1)

    main(sys.argv[1])
