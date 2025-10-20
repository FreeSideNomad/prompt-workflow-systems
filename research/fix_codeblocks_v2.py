#!/usr/bin/env python3
"""
Script to add language specifiers to code blocks in markdown.
This version properly handles nested code blocks and uses a stack-based approach.
"""

import re

def detect_language_from_context(lines, block_start_idx, block_content):
    """
    Detect the appropriate language for a code block based on surrounding context.

    Args:
        lines: List of all lines in the file
        block_start_idx: Index of the line with ```
        block_content: The actual content inside the code block

    Returns:
        Language string (python, json, yaml, bash, text, markdown)
    """
    # Look at previous 10 lines for context
    context_start = max(0, block_start_idx - 10)
    context_lines = lines[context_start:block_start_idx]
    context = ' '.join(context_lines).lower()

    code_content = '\n'.join(block_content)

    # Check for template/placeholder syntax (these should remain as text or markdown)
    if '{{' in code_content and '}}' in code_content:
        # This is a template showing placeholder syntax
        return 'text'

    # Check for string interpolation patterns
    if '{language}' in code_content or '{code}' in code_content:
        return 'text'

    # Strong Python indicators
    python_patterns = [
        r'\bimport\s+\w+',
        r'\bfrom\s+\w+\s+import',
        r'\bdef\s+\w+\s*\(',
        r'\bclass\s+\w+',
        r'if __name__\s*==',
        r'print\s*\(',
    ]
    if any(re.search(pattern, code_content) for pattern in python_patterns):
        return 'python'

    # JSON indicators - must be valid JSON structure
    stripped = code_content.strip()
    if (stripped.startswith('{') or stripped.startswith('[')) and (stripped.endswith('}') or stripped.endswith(']')):
        # Check for JSON-like patterns
        if '"' in code_content and ':' in code_content:
            # Additional checks to avoid false positives
            if not any(kw in code_content for kw in ['def ', 'class ', 'import ', 'function ']):
                return 'json'

    # YAML indicators
    yaml_patterns = [
        r'^\w+:',  # Key-value pairs
        r'^  \w+:',  # Indented key-value pairs
        r'^---',  # YAML document separator
    ]
    if any(re.search(pattern, code_content, re.MULTILINE) for pattern in yaml_patterns):
        # Make sure it's not Python
        if not any(kw in code_content for kw in ['def ', 'class ', 'import ', 'from ']):
            return 'yaml'

    # Bash indicators
    bash_patterns = [
        r'#!/bin/bash',
        r'#!/usr/bin/env',
        r'^\$ ',
        r'\bexport\s+\w+=',
        r'\becho\s+',
        r'\bcd\s+',
        r'\bls\s+',
        r'\bmkdir\s+',
    ]
    if any(re.search(pattern, code_content, re.MULTILINE) for pattern in bash_patterns):
        return 'bash'

    # Context-based detection from surrounding text
    if 'python' in context or 'import' in context.lower():
        if any(kw in code_content for kw in ['import', 'def ', 'class ', 'print(', 'self.']):
            return 'python'

    if 'json' in context:
        return 'json'

    if 'yaml' in context or 'frontmatter' in context:
        return 'yaml'

    if 'bash' in context or 'command' in context or 'shell' in context:
        return 'bash'

    if 'markdown' in context:
        return 'markdown'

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
    code_block_stack = []  # Track nested code blocks

    i = 0
    while i < len(lines):
        stripped = lines[i].rstrip()

        # Check if line starts with ```
        if stripped.startswith('```'):
            if not code_block_stack:
                # Opening a new code block
                if stripped == '```':
                    # No language specifier - need to fix this
                    # Find the closing marker and get content
                    block_content = []
                    j = i + 1
                    while j < len(lines) and not lines[j].rstrip().startswith('```'):
                        block_content.append(lines[j].rstrip())
                        j += 1

                    # Detect language
                    language = detect_language_from_context(lines, i, block_content)

                    # Replace the line
                    lines[i] = f'```{language}\n'
                    modified = True
                    fixed_count += 1

                    # Track language counts
                    language_counts[language] = language_counts.get(language, 0) + 1

                    code_block_stack.append(language)
                else:
                    # Has language specifier
                    lang = stripped[3:].strip()
                    code_block_stack.append(lang)
            else:
                # Closing a code block
                if code_block_stack:
                    code_block_stack.pop()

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

    print("Starting code block fix (v2)...")
    print(f"Processing: {file_path}")
    print()

    result = fix_code_blocks(file_path)

    print(f"Fixed {result['fixed_count']} code blocks")
    print()
    print("Breakdown by language:")
    for lang, count in sorted(result['language_counts'].items()):
        print(f"  {lang}: {count}")
