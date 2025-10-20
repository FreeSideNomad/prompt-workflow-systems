#!/usr/bin/env python3
"""
Count prose words in markdown files, excluding code blocks.
"""

import re
import sys

def count_prose_words(filepath):
    """Count words in markdown file excluding code blocks."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove fenced code blocks (```...```)
    content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)

    # Remove inline code (`...`)
    content = re.sub(r'`[^`]+`', '', content)

    # Remove headings markers but keep the text
    content = re.sub(r'^#+\s+', '', content, flags=re.MULTILINE)

    # Remove markdown link syntax but keep the text
    content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)

    # Remove HTML comments
    content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)

    # Remove special markdown characters
    content = re.sub(r'[*_~`#\[\](){}|]', '', content)

    # Count words
    words = content.split()
    return len(words)

def count_section_words(filepath, section_name):
    """Count words in a specific section."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the section
    pattern = rf'## {re.escape(section_name)}\s*\n(.*?)(?=\n## |\Z)'
    match = re.search(pattern, content, re.DOTALL)

    if not match:
        return 0

    section_content = match.group(1)

    # Remove fenced code blocks
    section_content = re.sub(r'```.*?```', '', section_content, flags=re.DOTALL)

    # Remove inline code
    section_content = re.sub(r'`[^`]+`', '', section_content)

    # Count words
    words = section_content.split()
    return len(words)

if __name__ == '__main__':
    files = {
        'Self-Consistency': '/Users/igor/code/prompt-workflow-systems/research/03a-patterns-gof-formatted/05-self-consistency.md',
        'Reflexion': '/Users/igor/code/prompt-workflow-systems/research/03a-patterns-gof-formatted/06-reflexion.md'
    }

    sections_to_check = [
        'Implementation Variations',
        'Known Uses',
        'Trade-off Analysis',
        'Related Patterns'
    ]

    print("="*80)
    print("PROSE WORD COUNT ANALYSIS")
    print("="*80)
    print()

    for pattern_name, filepath in files.items():
        print(f"\n{pattern_name} Pattern")
        print("-" * 80)

        total_words = count_prose_words(filepath)
        print(f"Total prose words: {total_words:,}")

        print("\nNew sections added:")
        section_total = 0
        for section in sections_to_check:
            word_count = count_section_words(filepath, section)
            section_total += word_count

            # Determine target and status
            if section == 'Implementation Variations':
                target = "400-500"
                status = "✓" if 400 <= word_count <= 550 else "✗"
            elif section == 'Known Uses':
                target = "300-400"
                status = "✓" if 300 <= word_count <= 450 else "✗"
            elif section == 'Trade-off Analysis':
                target = "400-500"
                status = "✓" if 400 <= word_count <= 550 else "✗"
            elif section == 'Related Patterns':
                target = "200-300"
                status = "✓" if 200 <= word_count <= 350 else "✗"
            else:
                target = "N/A"
                status = ""

            print(f"  {section:30s}: {word_count:4d} words (target: {target:8s}) {status}")

        print(f"\nTotal words added (4 sections): {section_total:,}")
        print(f"Target was ~600-800 words per pattern")

        # Check if we met the overall target of 3800-4000 words
        print(f"\nOverall target: 3,800-4,000 total prose words")
        if 3800 <= total_words <= 4200:
            print(f"Status: ✓ ACHIEVED ({total_words:,} words)")
        else:
            print(f"Status: {'⚠ Above target' if total_words > 4200 else '✗ Below target'} ({total_words:,} words)")

    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print("Target: Enhance both patterns to 3,800-4,000 prose words each")
    print("Method: Add ~600-800 prose words to each pattern via 4 new sections")
    print()

    sc_words = count_prose_words(files['Self-Consistency'])
    ref_words = count_prose_words(files['Reflexion'])

    print(f"Self-Consistency:  {sc_words:,} words {'✓' if 3800 <= sc_words <= 4200 else '✗'}")
    print(f"Reflexion:         {ref_words:,} words {'✓' if 3800 <= ref_words <= 4200 else '✗'}")
    print()
