#!/usr/bin/env python3
"""
Process oversized code blocks in the guide.
Identifies blocks >200 lines and provides extraction recommendations.
"""

import re
from typing import List, Dict, Tuple

# Oversized blocks from quality report (line number: size, language, context)
OVERSIZED_BLOCKS = {
    # Ultra-critical (>600 lines)
    3666: (693, 'python', 'Building Block - Defaulting Agent example'),
    13945: (748, 'python', 'Pattern - ReAct implementation'),
    15550: (715, 'python', 'Pattern - Complex chaining'),
    19737: (611, 'python', 'Memory/state management'),

    # Critical (400-600 lines)
    17649: (520, 'python', 'LangGraph Implementation'),
    18191: (493, 'python', 'LangGraph Hierarchical Implementation'),
    16653: (480, 'python', 'Delegation pattern'),
    17155: (472, 'python', 'Advanced: Conditional Chaining'),
    9129: (440, 'python', 'Case Study 3: Research Report Generator'),

    # Large (200-400 lines)
    2873: (392, 'python', 'Building Block 3: Input/Output Contracts'),
    9929: (392, 'python', 'Example: Minimal Evaluation Code'),
    8677: (384, 'python', 'Case Study 2: Code Review Assistant'),
    3288: (373, 'python', 'Building Block 4: Handling Ambiguity'),
    19054: (361, 'markdown', 'Skill file example'),
    16288: (343, 'python', 'Parallel delegation'),
    21591: (342, 'python', 'LangGraph Checkpointing'),
    5850: (327, 'python', 'Caching example'),
    7838: (315, 'python', 'Case study implementation'),
    7539: (294, 'python', 'Model router'),
    6182: (290, 'python', 'Streaming example'),
    7068: (289, 'python', 'Parallel execution'),
    14713: (257, 'python', 'ReAct trace output'),
    5589: (254, 'python', 'Human-in-the-Loop (HITL)'),
    10956: (250, 'python', 'Promising New Capabilities'),
    20559: (243, 'yaml', 'View example skill files'),
    8376: (242, 'python', 'Case Study 1: Documentation Q&A'),
    19420: (242, 'python', 'State persistence'),
    6833: (230, 'python', 'Performance Optimization'),
    2163: (228, 'python', 'Building Block 1: Todo app example'),
    2408: (274, 'markdown', 'Building Block 2: Prompt Packs (Skills)'),
}

# Processing strategy for each block type
STRATEGIES = {
    'case_study': 'EXTRACT',  # Extract to code/examples/case-studies/
    'langgraph': 'EXTRACT',   # Extract to code/examples/advanced/langgraph/
    'building_block': 'SPLIT', # Split into annotated sections
    'pattern': 'EXTRACT',      # Extract to code/examples/patterns/
    'skill_file': 'REFERENCE', # Keep excerpt, reference external file
    'trace': 'TRUNCATE',       # Show first/last sections only
}

def classify_block(context: str) -> str:
    """Classify block type based on context."""
    context_lower = context.lower()

    if 'case study' in context_lower:
        return 'case_study'
    elif 'langgraph' in context_lower:
        return 'langgraph'
    elif 'building block' in context_lower:
        return 'building_block'
    elif 'skill' in context_lower:
        return 'skill_file'
    elif 'trace' in context_lower or 'output' in context_lower:
        return 'trace'
    else:
        return 'pattern'

def get_processing_plan() -> Dict[str, List[Tuple[int, int, str, str]]]:
    """Generate processing plan grouped by strategy."""
    plan = {
        'EXTRACT': [],
        'SPLIT': [],
        'REFERENCE': [],
        'TRUNCATE': []
    }

    for line_num, (size, lang, context) in OVERSIZED_BLOCKS.items():
        block_type = classify_block(context)
        strategy = STRATEGIES.get(block_type, 'EXTRACT')
        plan[strategy].append((line_num, size, lang, context))

    # Sort by size (largest first)
    for strategy in plan:
        plan[strategy].sort(key=lambda x: x[1], reverse=True)

    return plan

def print_plan():
    """Print the processing plan."""
    plan = get_processing_plan()

    print("=" * 80)
    print("PROCESSING PLAN FOR 30 OVERSIZED CODE BLOCKS")
    print("=" * 80)
    print()

    total = sum(len(blocks) for blocks in plan.values())
    print(f"Total blocks to process: {total}")
    print()

    for strategy, blocks in plan.items():
        if blocks:
            print(f"\n{strategy} ({len(blocks)} blocks):")
            print("-" * 80)
            for line_num, size, lang, context in blocks:
                print(f"  Line {line_num:5d}: {size:3d} lines ({lang:8s}) - {context}")

    print("\n" + "=" * 80)
    print("RECOMMENDED FILES TO CREATE:")
    print("=" * 80)

    extract_blocks = plan['EXTRACT']
    if extract_blocks:
        print("\ncode/examples/case-studies/")
        for line_num, size, lang, context in extract_blocks:
            if 'case study' in context.lower():
                filename = context.lower().replace('case study ', '').replace(': ', '_').replace(' ', '_')
                print(f"  - {filename}.py")

        print("\ncode/examples/advanced/langgraph/")
        for line_num, size, lang, context in extract_blocks:
            if 'langgraph' in context.lower():
                filename = context.lower().replace('langgraph ', '').replace(' ', '_')
                print(f"  - {filename}.py")

        print("\ncode/examples/patterns/")
        for line_num, size, lang, context in extract_blocks:
            if 'pattern' in context.lower() or ('langgraph' not in context.lower() and 'case study' not in context.lower()):
                filename = context.lower().replace(' ', '_').replace(':', '').replace('-', '_')
                print(f"  - {filename}.py")

if __name__ == "__main__":
    print_plan()
