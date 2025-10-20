#!/usr/bin/env python3
"""
Verify that all remaining ``` markers are closing markers.
"""

def verify_code_blocks(file_path):
    """Check if all ``` without language are closing markers."""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Track code block state
    in_code_block = False
    issues = []
    opening_markers = 0
    closing_markers = 0

    for i, line in enumerate(lines, 1):
        stripped = line.rstrip()

        # Check for code block markers
        if stripped.startswith('```'):
            if not in_code_block:
                # Opening marker
                in_code_block = True
                opening_markers += 1
                # Check if it has a language specifier
                if stripped == '```':
                    issues.append((i, 'OPENING marker without language', line.strip()))
            else:
                # Closing marker
                in_code_block = False
                closing_markers += 1
                if stripped != '```':
                    issues.append((i, 'CLOSING marker has unexpected content', line.strip()))

    print(f"Opening markers: {opening_markers}")
    print(f"Closing markers: {closing_markers}")
    print(f"Balanced: {'YES' if opening_markers == closing_markers else 'NO'}")
    print()

    if issues:
        print(f"Found {len(issues)} issues:")
        for line_num, issue_type, content in issues[:20]:  # Show first 20
            print(f"  Line {line_num}: {issue_type}")
            print(f"    Content: {content}")
    else:
        print("All code blocks are correctly formatted!")

    return len(issues) == 0


if __name__ == '__main__':
    file_path = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'
    verify_code_blocks(file_path)
