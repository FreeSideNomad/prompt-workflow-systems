#!/usr/bin/env python3
"""
Script to add language specifiers to code blocks in markdown.
Reads the file, identifies code blocks without language specifiers,
and adds appropriate language based on context.
"""

import re

def detect_language_from_context(lines, block_start_idx):
    """
    Detect the appropriate language for a code block based on surrounding context.

    Args:
        lines: List of all lines in the file
        block_start_idx: Index of the line with ```

    Returns:
        Language string (python, json, yaml, bash, text, markdown)
    """
    # Look at previous 5 lines for context
    context_start = max(0, block_start_idx - 5)
    context_lines = lines[context_start:block_start_idx]
    context = ' '.join(context_lines).lower()

    # Look at next few lines inside the block
    next_lines = []
    for i in range(block_start_idx + 1, min(block_start_idx + 10, len(lines))):
        if lines[i].strip() == '```':
            break
        next_lines.append(lines[i])

    code_content = '\n'.join(next_lines)

    # Check for template/placeholder syntax
    if '{{' in code_content and '}}' in code_content:
        return 'markdown'

    if '{' in code_content and '}' in code_content and (':' in code_content or 'language' in code_content):
        return 'text'

    # Python indicators
    if any(indicator in code_content for indicator in ['import ', 'def ', 'class ', 'print(', 'if __name__', 'from ']):
        return 'python'

    # JSON indicators
    if code_content.strip().startswith('{') or code_content.strip().startswith('['):
        if '"' in code_content and ':' in code_content:
            return 'json'

    # YAML indicators
    if re.search(r'^\w+:', code_content, re.MULTILINE):
        if not any(indicator in code_content for indicator in ['def ', 'class ', 'import ']):
            return 'yaml'

    # Bash indicators
    if any(indicator in code_content for indicator in ['#!/bin/', '$ ', 'export ', 'echo ', 'cd ', 'ls ']):
        return 'bash'

    # Context-based detection
    if 'python' in context or 'function' in context or 'example' in context:
        if 'import ' in code_content or 'def ' in code_content:
            return 'python'

    if 'json' in context:
        return 'json'

    if 'yaml' in context or 'config' in context:
        return 'yaml'

    if 'bash' in context or 'command' in context or 'shell' in context:
        return 'bash'

    # Default to text for unclear cases
    return 'text'


def fix_code_blocks(file_path):
    """
    Add language specifiers to all code blocks without them.

    Args:
        file_path: Path to the markdown file

    Returns:
        Dict with statistics
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    modified = False
    language_counts = {}
    fixed_count = 0

    i = 0
    while i < len(lines):
        # Check if line is exactly ``` (opening marker without language)
        if lines[i].rstrip() == '```':
            # Detect language from context
            language = detect_language_from_context(lines, i)

            # Replace the line
            lines[i] = f'```{language}\n'
            modified = True
            fixed_count += 1

            # Track language counts
            language_counts[language] = language_counts.get(language, 0) + 1

            # Skip to closing ``` to avoid processing the same block
            i += 1
            while i < len(lines) and lines[i].rstrip() != '```':
                i += 1

        i += 1

    if modified:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)

    return {
        'fixed_count': fixed_count,
        'language_counts': language_counts
    }


if __name__ == '__main__':
    file_path = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'

    print("Starting code block fix...")
    print(f"Processing: {file_path}")
    print()

    result = fix_code_blocks(file_path)

    print(f"Fixed {result['fixed_count']} code blocks")
    print()
    print("Breakdown by language:")
    for lang, count in sorted(result['language_counts'].items()):
        print(f"  {lang}: {count}")
