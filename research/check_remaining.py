#!/usr/bin/env python3
"""
Check which remaining ``` markers are opening vs closing.
"""

def check_remaining_blocks(file_path):
    """Check if remaining bare ``` are opening or closing markers."""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_block = False
    bare_markers = []

    for i, line in enumerate(lines, 1):
        stripped = line.rstrip()

        if stripped.startswith('```'):
            if stripped == '```':
                # Bare marker
                if in_block:
                    bare_markers.append((i, 'CLOSING'))
                else:
                    bare_markers.append((i, 'OPENING'))
            # Toggle state regardless
            in_block = not in_block

    print(f"Total bare ``` markers: {len(bare_markers)}")
    opening = [m for m in bare_markers if m[1] == 'OPENING']
    closing = [m for m in bare_markers if m[1] == 'CLOSING']

    print(f"Opening markers (NEED FIX): {len(opening)}")
    print(f"Closing markers (OK): {len(closing)}")
    print()

    if opening:
        print("Opening markers that need language specifiers:")
        for line_num, marker_type in opening[:20]:
            print(f"  Line {line_num}")

    return opening


if __name__ == '__main__':
    file_path = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'
    opening = check_remaining_blocks(file_path)
