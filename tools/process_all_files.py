#!/usr/bin/env python3
"""
Script to replace long code blocks with minimal placeholders in all pattern and section files.

Strategy:
- For pattern files (01-15): Replace main implementation code blocks
- For section files: Replace illustrative examples
- Keep code blocks under ~15 lines with pointers to full code
"""

import re
from pathlib import Path
from typing import List, Tuple

BASE_DIR = Path("/Users/igor/code/prompt-workflow-systems")

# Mapping pattern numbers to code paths
PATTERN_MAP = {
    "01": ("chain-of-thought", "code/examples/01-chain-of-thought/basic_cot.py"),
    "02": ("react", "code/examples/02-react/basic_react.py"),
    "03": ("tree-of-thoughts", "code/examples/03-tree-of-thoughts/basic_tot.py"),
    "04": ("planner-executor-critic", "code/examples/04-planner-executor-critic/basic_pec.py"),
    "05": ("self-consistency", "code/examples/05-self-consistency/basic_self_consistency.py"),
    "06": ("reflexion", "code/examples/06-reflexion/basic_reflexion.py"),
    "07": ("clarifier-loop", "code/examples/07-clarifier-loop/basic_clarifier_loop.py"),
    "08": ("modular-prompt-packs-skills", "code/examples/08-modular-prompt-packs-skills/basic_skills.py"),
    "09": ("orchestrator-worker", "code/examples/09-orchestrator-worker/basic_orchestrator_worker.py"),
    "10": ("sequential-workflow", "code/examples/10-sequential-workflow/basic_sequential_workflow.py"),
    "11": ("prompt-chaining", "code/examples/11-prompt-chaining/basic_prompt_chaining.py"),
    "12": ("routing", "code/examples/12-routing/basic_routing.py"),
    "13": ("memory-patterns", "code/examples/13-memory-patterns/basic_memory_patterns.py"),
    "14": ("vector-store-rag", "code/examples/14-vector-store-rag/basic_vector_store_rag.py"),
    "15": ("hierarchical-workflow", "code/examples/15-hierarchical-workflow/basic_hierarchical_workflow.py"),
}


def extract_pattern_number(filename: str) -> str:
    """Extract pattern number from filename (e.g., '01-chain-of-thought.md' -> '01')."""
    match = re.match(r'(\d{2})-', filename)
    return match.group(1) if match else None


def simplify_code_block(code: str, code_path: str) -> str:
    """
    Create a minimal version of a code block.
    Keep only the most essential lines and add a pointer to full code.
    """
    lines = code.strip().split('\n')

    # If already short, just add the header
    if len(lines) <= 15:
        header = f"# Simplified for illustration\n# Full implementation: {code_path}\n\n"
        return header + code.strip()

    # Extract function/class signature and key logic
    simplified = []
    in_docstring = False
    found_def_or_class = False

    for line in lines:
        stripped = line.strip()

        # Keep imports
        if stripped.startswith(('import ', 'from ')):
            simplified.append(line)
            continue

        # Keep class/function definitions
        if stripped.startswith(('def ', 'class ')):
            simplified.append(line)
            found_def_or_class = True
            continue

        # Skip docstrings
        if '"""' in stripped or "'''" in stripped:
            in_docstring = not in_docstring
            continue
        if in_docstring:
            continue

        # Keep return statements and key logic
        if any(keyword in stripped for keyword in ['return ', 'for ', 'if ', 'while ', '=']):
            if len(simplified) < 12:  # Limit to ~12 lines of logic
                simplified.append(line)

    # Add header and footer
    header = f"# Simplified for illustration\n# Full implementation: {code_path}\n\n"
    return header + '\n'.join(simplified)


def find_code_blocks(content: str, lang: str = "python") -> List[Tuple[int, int, str]]:
    """
    Find all code blocks of a given language.
    Returns list of (start_pos, end_pos, code_content) tuples.
    """
    blocks = []
    pattern = f"```{lang}\n(.*?)\n```"

    for match in re.finditer(pattern, content, re.DOTALL):
        blocks.append((match.start(), match.end(), match.group(1)))

    return blocks


def process_pattern_file(filepath: Path) -> Tuple[int, str]:
    """
    Process a pattern file, replacing large code blocks.
    Returns (num_blocks_replaced, status_message).
    """
    pattern_num = extract_pattern_number(filepath.name)
    if not pattern_num or pattern_num not in PATTERN_MAP:
        return 0, f"Skipped (no pattern mapping)"

    pattern_name, code_path = PATTERN_MAP[pattern_num]

    with open(filepath, 'r') as f:
        content = f.read()

    original_content = content
    blocks = find_code_blocks(content)

    replacements = 0
    # Process in reverse order to maintain position indices
    for start, end, code in reversed(blocks):
        # Only replace blocks longer than 20 lines
        if code.count('\n') > 20:
            simplified = simplify_code_block(code, code_path)
            content = content[:start] + f"```python\n{simplified}\n```" + content[end:]
            replacements += 1

    # Only write if we made changes
    if content != original_content:
        with open(filepath, 'w') as f:
            f.write(content)
        return replacements, f"Replaced {replacements} blocks"
    else:
        return 0, "No large blocks found"


def process_all_patterns():
    """Process all pattern files."""
    pattern_dir = BASE_DIR / "research" / "03a-patterns-gof-formatted"
    pattern_files = sorted(pattern_dir.glob("[0-9][0-9]-*.md"))

    print("PROCESSING PATTERN FILES")
    print("=" * 80)

    total_replaced = 0
    for pf in pattern_files:
        count, status = process_pattern_file(pf)
        total_replaced += count
        print(f"{pf.name:45} {status}")

    print(f"\nTotal blocks replaced in patterns: {total_replaced}")
    return total_replaced


def main():
    """Main entry point."""
    total = process_all_patterns()
    print(f"\n{'='*80}")
    print(f"GRAND TOTAL: {total} code blocks replaced")
    print(f"{'='*80}")


if __name__ == "__main__":
    main()
