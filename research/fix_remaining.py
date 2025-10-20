#!/usr/bin/env python3
"""
Fix all remaining code blocks without language specifiers.
"""

def fix_remaining_blocks(file_path):
    """Fix all remaining opening markers without language."""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_block = False
    fixed_count = 0

    for i, line in enumerate(lines):
        stripped = line.rstrip()

        if stripped.startswith('```'):
            if not in_block:
                # Opening marker
                if stripped == '```':
                    # Need to fix - add 'text' as default
                    lines[i] = '```text\n'
                    fixed_count += 1
                    print(f"Fixed line {i+1}")
                in_block = True
            else:
                # Closing marker
                in_block = False

    if fixed_count > 0:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"\nFixed {fixed_count} code blocks")
    else:
        print("No code blocks to fix!")

    return fixed_count


if __name__ == '__main__':
    file_path = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'
    fix_remaining_blocks(file_path)
