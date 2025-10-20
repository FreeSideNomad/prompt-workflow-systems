#!/usr/bin/env python3
"""
Script to replace code blocks in markdown files with minimal placeholders.
"""

import re
import os
from pathlib import Path

# Mapping of patterns to their code files
PATTERN_CODE_MAP = {
    "01-chain-of-thought": "code/examples/01-chain-of-thought/basic_cot.py",
    "02-react": "code/examples/02-react/basic_react.py",
    "03-tree-of-thoughts": "code/examples/03-tree-of-thoughts/basic_tot.py",
    "04-planner-executor-critic": "code/examples/04-planner-executor-critic/basic_pec.py",
    "05-self-consistency": "code/examples/05-self-consistency/basic_self_consistency.py",
    "06-reflexion": "code/examples/06-reflexion/basic_reflexion.py",
    "07-clarifier-loop": "code/examples/07-clarifier-loop/basic_clarifier_loop.py",
    "08-modular-prompt-packs-skills": "code/examples/08-modular-prompt-packs-skills/basic_skills.py",
    "09-orchestrator-worker": "code/examples/09-orchestrator-worker/basic_orchestrator_worker.py",
    "10-sequential-workflow": "code/examples/10-sequential-workflow/basic_sequential_workflow.py",
    "11-prompt-chaining": "code/examples/11-prompt-chaining/basic_prompt_chaining.py",
    "12-routing": "code/examples/12-routing/basic_routing.py",
    "13-memory-patterns": "code/examples/13-memory-patterns/basic_memory_patterns.py",
    "14-vector-store-rag": "code/examples/14-vector-store-rag/basic_vector_store_rag.py",
    "15-hierarchical-workflow": "code/examples/15-hierarchical-workflow/basic_hierarchical_workflow.py",
}


def count_code_blocks(content: str, lang: str = "python") -> int:
    """Count code blocks in markdown content."""
    pattern = f"```{lang}"
    return content.count(pattern)


def analyze_file(filepath: Path) -> dict:
    """Analyze a markdown file for code blocks."""
    with open(filepath, 'r') as f:
        content = f.read()

    return {
        "path": str(filepath),
        "python_blocks": count_code_blocks(content, "python"),
        "yaml_blocks": count_code_blocks(content, "yaml"),
        "all_blocks": content.count("```") // 2,  # Pairs of ```
    }


def main():
    """Analyze all pattern and section files."""
    base_dir = Path("/Users/igor/code/prompt-workflow-systems")

    # Analyze pattern files
    pattern_dir = base_dir / "research" / "03a-patterns-gof-formatted"
    pattern_files = sorted(pattern_dir.glob("*.md"))

    print("PATTERN FILES:")
    print("=" * 80)
    total_python = 0
    for pf in pattern_files:
        if pf.stem in ["anti-patterns-summary", "hitl-analysis", "hitl-comprehensive"]:
            continue
        info = analyze_file(pf)
        print(f"{pf.name:40} Python: {info['python_blocks']:2}  YAML: {info['yaml_blocks']:2}  Total: {info['all_blocks']:2}")
        total_python += info['python_blocks']

    print(f"\nTotal Python blocks in patterns: {total_python}")

    # Analyze section files
    print("\n\nSECTION FILES:")
    print("=" * 80)
    section_dir = base_dir / "research" / "03-section-drafts"
    section_files = sorted(section_dir.glob("*.md"))

    section_python = 0
    for sf in section_files:
        if sf.stem in ["anti-patterns-summary", "hitl-analysis", "hitl-comprehensive"]:
            continue
        info = analyze_file(sf)
        print(f"{sf.name:40} Python: {info['python_blocks']:2}  YAML: {info['yaml_blocks']:2}  Total: {info['all_blocks']:2}")
        section_python += info['python_blocks']

    print(f"\nTotal Python blocks in sections: {section_python}")
    print(f"\nGRAND TOTAL: {total_python + section_python} Python code blocks")


if __name__ == "__main__":
    main()
