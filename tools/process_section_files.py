#!/usr/bin/env python3
"""
Process section files - more conservative approach since these are educational examples.
Only replace very long blocks (>30 lines) with simplified versions.
"""

import re
from pathlib import Path

BASE_DIR = Path("/Users/igor/code/prompt-workflow-systems")


def simplify_code_minimal(code: str) -> str:
    """
    Create minimal version showing only structure.
    For section files, we're more conservative.
    """
    lines = code.strip().split('\n')

    # If already reasonably short, keep it
    if len(lines) <= 25:
        return code.strip()

    # Extract key elements
    simplified = []
    in_docstring = False
    function_count = 0

    for line in lines:
        stripped = line.strip()

        # Keep imports (first few only)
        if stripped.startswith(('import ', 'from ')) and len(simplified) < 3:
            simplified.append(line)
            continue

        # Keep class/function definitions
        if stripped.startswith(('def ', 'class ')):
            simplified.append(line)
            function_count += 1
            if function_count > 3:  # Limit to first 3 functions
                simplified.append("    # ... additional implementation ...")
                break
            continue

        # Skip docstrings
        if '"""' in stripped or "'''" in stripped:
            in_docstring = not in_docstring
            if in_docstring:
                simplified.append(line)
            continue
        if in_docstring:
            continue

        # Keep key logic lines (but limit)
        if any(keyword in stripped for keyword in ['return ', '=', 'if ', 'for ']):
            if len(simplified) < 15:
                simplified.append(line)

    header = "# Simplified for illustration\n# See full examples in code/examples/\n\n"
    return header + '\n'.join(simplified)


def process_section_file(filepath: Path) -> tuple[int, str]:
    """Process a section file, replacing only very large code blocks."""
    with open(filepath, 'r') as f:
        content = f.read()

    original_content = content

    # Find Python code blocks
    pattern = r"```python\n(.*?)\n```"
    blocks = [(m.start(), m.end(), m.group(1)) for m in re.finditer(pattern, content, re.DOTALL)]

    replacements = 0
    # Process in reverse to maintain indices
    for start, end, code in reversed(blocks):
        # Only replace blocks longer than 30 lines
        if code.count('\n') > 30:
            simplified = simplify_code_minimal(code)
            content = content[:start] + f"```python\n{simplified}\n```" + content[end:]
            replacements += 1

    if content != original_content:
        with open(filepath, 'w') as f:
            f.write(content)
        return replacements, f"Replaced {replacements} large blocks"
    else:
        return 0, "No very large blocks found"


def process_all_sections():
    """Process all section files."""
    section_dir = BASE_DIR / "research" / "03-section-drafts"
    section_files = sorted(section_dir.glob("[0-9][0-9]-*.md"))

    print("PROCESSING SECTION FILES")
    print("=" * 80)

    total_replaced = 0
    for sf in section_files:
        count, status = process_section_file(sf)
        total_replaced += count
        print(f"{sf.name:45} {status}")

    print(f"\nTotal blocks replaced in sections: {total_replaced}")
    return total_replaced


def main():
    """Main entry point."""
    total = process_all_sections()
    print(f"\n{'='*80}")
    print(f"GRAND TOTAL: {total} code blocks replaced")
    print(f"{'='*80}")


if __name__ == "__main__":
    main()
