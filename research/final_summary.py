#!/usr/bin/env python3
"""
Generate final summary of code block fixes.
"""

def analyze_code_blocks(file_path):
    """Analyze all code blocks in the file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_block = False
    language_counts = {}
    opening_markers = []
    closing_markers = 0
    bare_opening = 0

    for i, line in enumerate(lines, 1):
        stripped = line.rstrip()

        if stripped.startswith('```'):
            if not in_block:
                # Opening marker
                if stripped == '```':
                    bare_opening += 1
                    opening_markers.append((i, 'NONE'))
                else:
                    lang = stripped[3:].strip()
                    language_counts[lang] = language_counts.get(lang, 0) + 1
                    opening_markers.append((i, lang))
                in_block = True
            else:
                # Closing marker
                closing_markers += 1
                in_block = False

    total_opening = len(opening_markers)

    print("=" * 70)
    print("CODE BLOCK ANALYSIS - FINAL SUMMARY")
    print("=" * 70)
    print()
    print(f"Total opening markers: {total_opening}")
    print(f"Total closing markers: {closing_markers}")
    print(f"Balanced: {'YES' if total_opening == closing_markers else 'NO'}")
    print()
    print(f"Opening markers WITHOUT language: {bare_opening}")
    print(f"Opening markers WITH language: {total_opening - bare_opening}")
    print()

    if bare_opening > 0:
        print("WARNING: Found opening markers without language specifiers:")
        for line_num, lang in opening_markers:
            if lang == 'NONE':
                print(f"  Line {line_num}")
    else:
        print("SUCCESS: All opening markers have language specifiers!")

    print()
    print("Language distribution:")
    print("-" * 70)
    for lang, count in sorted(language_counts.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {lang:20s}: {count:3d}")
    print()
    print(f"Total languages used: {len(language_counts)}")


if __name__ == '__main__':
    file_path = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'
    analyze_code_blocks(file_path)
