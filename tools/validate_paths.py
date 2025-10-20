#!/usr/bin/env python3
"""
Validate that all code placeholders reference existing files.
"""

import re
from pathlib import Path

BASE_DIR = Path("/Users/igor/code/prompt-workflow-systems")


def find_code_references(content: str) -> list[str]:
    """Find all # Full implementation: code/... references."""
    pattern = r'# Full implementation: (code/.*?\.py)'
    matches = re.findall(pattern, content)

    # Also check for older format
    pattern2 = r'# Full: (code/.*?\.py)'
    matches2 = re.findall(pattern2, content)

    return matches + matches2


def validate_file(filepath: Path) -> tuple[int, int, list]:
    """
    Validate all code references in a file.
    Returns (total_refs, valid_refs, invalid_refs_list).
    """
    with open(filepath, 'r') as f:
        content = f.read()

    refs = find_code_references(content)
    invalid = []

    for ref in refs:
        full_path = BASE_DIR / ref
        if not full_path.exists():
            invalid.append((ref, str(full_path)))

    return len(refs), len(refs) - len(invalid), invalid


def main():
    """Validate all markdown files."""

    # Pattern files
    pattern_dir = BASE_DIR / "research" / "03a-patterns-gof-formatted"
    pattern_files = sorted(pattern_dir.glob("[0-9][0-9]-*.md"))

    # Section files
    section_dir = BASE_DIR / "research" / "03-section-drafts"
    section_files = sorted(section_dir.glob("[0-9][0-9]-*.md"))

    all_files = list(pattern_files) + list(section_files)

    print("VALIDATING CODE REFERENCES")
    print("=" * 80)

    total_refs = 0
    total_valid = 0
    all_invalid = []

    for f in all_files:
        refs, valid, invalid = validate_file(f)
        total_refs += refs
        total_valid += valid

        if invalid:
            all_invalid.extend([(f.name, ref, path) for ref, path in invalid])
            status = f"FAILED: {len(invalid)} invalid references"
        elif refs > 0:
            status = f"OK: {valid} valid references"
        else:
            status = "No references found"

        if refs > 0 or invalid:
            print(f"{f.name:45} {status}")

    print("\n" + "=" * 80)
    print(f"SUMMARY:")
    print(f"  Total references: {total_refs}")
    print(f"  Valid references: {total_valid}")
    print(f"  Invalid references: {len(all_invalid)}")

    if all_invalid:
        print("\nINVALID REFERENCES:")
        print("=" * 80)
        for filename, ref, path in all_invalid:
            print(f"{filename}:")
            print(f"  Reference: {ref}")
            print(f"  Expected path: {path}")
            print(f"  Status: FILE NOT FOUND")
            print()
        return 1
    else:
        print("\nALL REFERENCES VALID!")
        return 0


if __name__ == "__main__":
    exit(main())
