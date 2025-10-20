#!/usr/bin/env python3
"""
Automated Code Block Reducer: Reduces oversized code blocks in the master guide.

Goal: Reduce all 30 blocks >200 lines to <100 lines by:
- Extracting full implementations to code/examples/advanced/
- Replacing with 30-line excerpts + file references
- Breaking trace outputs into annotated sections

Usage:
    python reduce_large_blocks.py [path/to/guide.md]
"""

import re
import sys
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import shutil


@dataclass
class CodeBlock:
    """Represents a code block with context."""
    start_line: int
    end_line: int
    language: str
    content: str
    line_count: int
    section_name: str = ""

    @property
    def is_trace_output(self) -> bool:
        """Detect if this is LLM trace/output."""
        indicators = [
            "→ Thought:",
            "→ Action:",
            "→ Observation:",
            "Output:",
            "Trace:",
            "Step 1:",
            "Step 2:",
            "=====",
            "# Output",
            "# Execution trace"
        ]
        return any(ind in self.content for ind in indicators)

    @property
    def is_langgraph_impl(self) -> bool:
        """Detect if this is a LangGraph implementation."""
        indicators = [
            "from langgraph",
            "StateGraph",
            "add_node",
            "add_edge",
            "compile()",
            "@langgraph"
        ]
        return any(ind in self.content for ind in indicators)

    @property
    def is_case_study(self) -> bool:
        """Detect if this is a case study implementation."""
        return "Case Study" in self.section_name

    def extract_key_excerpt(self, target_lines: int = 30) -> str:
        """Extract the most important lines from a code block."""
        lines = self.content.split('\n')

        if self.is_trace_output:
            # For traces: first 15 + last 15 lines
            if len(lines) <= target_lines:
                return self.content
            mid_point = len(lines) // 2
            excerpt_lines = (
                lines[:15] +
                [f"\n# ... ({len(lines) - 30} lines omitted) ...\n"] +
                lines[-15:]
            )
            return '\n'.join(excerpt_lines)

        # For implementation code: extract key sections
        if len(lines) <= target_lines:
            return self.content

        # Find important sections (classes, functions, main logic)
        important_indices = []
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in [
                'class ', 'def ', 'async def', 'import ',
                'from ', 'if __name__', '# Main', '# Key'
            ]):
                important_indices.append(i)

        # If we found structure, extract around it
        if important_indices:
            excerpt_lines = []
            last_idx = -5

            for idx in important_indices[:10]:  # Limit to first 10 important lines
                if idx - last_idx > 3:
                    if excerpt_lines:
                        excerpt_lines.append("\n# ...\n")
                    # Include 2 lines of context
                    start = max(0, idx - 1)
                    end = min(len(lines), idx + 3)
                    excerpt_lines.extend(lines[start:end])
                    last_idx = end

                if len(excerpt_lines) >= target_lines:
                    break

            if len(excerpt_lines) < target_lines and len(lines) > target_lines:
                excerpt_lines.append(f"\n# ... ({len(lines) - len(excerpt_lines)} additional lines) ...\n")

            return '\n'.join(excerpt_lines)

        # Fallback: first 30 lines
        return '\n'.join(lines[:target_lines] + [f"\n# ... ({len(lines) - target_lines} lines omitted) ...\n"])


def find_code_blocks_with_context(content: str) -> List[CodeBlock]:
    """Find all code blocks with their section context."""
    blocks = []
    lines = content.split('\n')

    # Track current section
    current_section = "Unknown"

    i = 0
    while i < len(lines):
        line = lines[i]

        # Track section headers
        if match := re.match(r'^#{1,3}\s+(.+)$', line):
            current_section = match.group(1).strip()

        # Match code block start
        if match := re.match(r'^```(\w*)$', line):
            language = match.group(1) or "none"
            start_line = i + 1
            block_lines = []
            i += 1

            # Find closing ```
            while i < len(lines):
                if lines[i].strip() == '```':
                    end_line = i + 1
                    blocks.append(CodeBlock(
                        start_line=start_line,
                        end_line=end_line,
                        language=language,
                        content='\n'.join(block_lines),
                        line_count=len(block_lines),
                        section_name=current_section
                    ))
                    break
                block_lines.append(lines[i])
                i += 1
        i += 1

    return blocks


def determine_reduction_strategy(block: CodeBlock) -> str:
    """Determine how to reduce a code block."""
    if block.line_count <= 100:
        return "skip"  # Already small enough

    if block.is_trace_output:
        return "truncate_trace"  # Show first/last 15 lines

    if block.is_langgraph_impl:
        return "extract_langgraph"  # Extract to advanced/

    if block.is_case_study:
        return "extract_case_study"  # Extract to examples/case-studies/

    if block.language in ["python", "javascript", "typescript"]:
        return "extract_implementation"  # Extract to appropriate location

    if block.language in ["markdown", "yaml"]:
        return "truncate_structured"  # Keep structure, reduce content

    return "truncate_generic"  # Generic reduction


def generate_file_reference(block: CodeBlock, file_path: str) -> str:
    """Generate a reference comment to the extracted file."""
    return f"""
**Full implementation:** See [`{file_path}`]({file_path})

**Key excerpt (30 lines):**
"""


def extract_to_file(block: CodeBlock, base_dir: Path, strategy: str, block_index: int) -> Optional[str]:
    """Extract code block to a file and return the file path."""

    if strategy == "extract_langgraph":
        # Determine specific pattern from section name
        section_lower = block.section_name.lower()

        if "sequential" in section_lower or "linear" in section_lower:
            filename = "langgraph_01_sequential_chain.py"
        elif "hierarchical" in section_lower:
            filename = "langgraph_02_hierarchical_orchestration.py"
        elif "conditional" in section_lower:
            filename = "langgraph_03_conditional_routing.py"
        elif "checkpointing" in section_lower or "memory" in section_lower:
            filename = "langgraph_04_checkpointing.py"
        else:
            filename = f"langgraph_{block_index:02d}_pattern.py"

        output_path = base_dir / "code" / "examples" / "advanced" / filename

    elif strategy == "extract_case_study":
        case_num = 1
        if "Case Study 2" in block.section_name:
            case_num = 2
        elif "Case Study 3" in block.section_name:
            case_num = 3

        filename = f"case_study_{case_num:02d}_full.py"
        output_path = base_dir / "code" / "examples" / "case-studies" / filename

    elif strategy == "extract_implementation":
        # Generic implementation extraction
        filename = f"extracted_impl_{block_index:02d}.py"
        output_path = base_dir / "code" / "examples" / "advanced" / filename

    else:
        return None  # No extraction needed

    # Create directory if needed
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write file with header
    header = f'''"""
Extracted from: {block.section_name}
Original length: {block.line_count} lines
Language: {block.language}

This is the complete implementation referenced in the guide.
"""

'''

    if block.language == "python":
        content_with_header = header + block.content
    else:
        content_with_header = block.content

    output_path.write_text(content_with_header, encoding='utf-8')

    # Return relative path from research/ directory
    return f"../code/examples/{output_path.parent.name}/{output_path.name}"


def reduce_block(block: CodeBlock, base_dir: Path, block_index: int) -> Tuple[str, Optional[str]]:
    """
    Reduce a code block and return (reduced_content, extracted_file_path).
    """
    strategy = determine_reduction_strategy(block)

    if strategy == "skip":
        return block.content, None

    # Extract to file if needed
    extracted_file = None
    if strategy in ["extract_langgraph", "extract_case_study", "extract_implementation"]:
        extracted_file = extract_to_file(block, base_dir, strategy, block_index)

    # Generate reduced content
    if strategy == "truncate_trace":
        lines = block.content.split('\n')
        if len(lines) > 30:
            reduced = '\n'.join(lines[:15] +
                               [f"\n# ... ({len(lines) - 30} lines of trace omitted) ...\n"] +
                               lines[-15:])
        else:
            reduced = block.content
        return reduced, None

    elif strategy in ["extract_langgraph", "extract_case_study", "extract_implementation"]:
        # Return excerpt + reference
        excerpt = block.extract_key_excerpt(30)
        return excerpt, extracted_file

    elif strategy == "truncate_structured":
        # For markdown/yaml: keep structure, reduce items
        lines = block.content.split('\n')
        if len(lines) > 50:
            # Keep first 40 lines + note about truncation
            reduced = '\n'.join(lines[:40] +
                               [f"\n# ... ({len(lines) - 40} additional lines omitted for brevity) ...\n"])
        else:
            reduced = block.content
        return reduced, None

    else:  # truncate_generic
        excerpt = block.extract_key_excerpt(30)
        return excerpt, None


def process_guide(guide_path: Path, dry_run: bool = False) -> Dict:
    """
    Process the guide and reduce all large code blocks.

    Returns statistics about the reduction.
    """
    print(f"Processing guide: {guide_path.name}")
    print("=" * 70)

    # Load content
    content = guide_path.read_text(encoding='utf-8')
    lines = content.split('\n')

    # Find all large blocks (>200 lines)
    all_blocks = find_code_blocks_with_context(content)
    large_blocks = [b for b in all_blocks if b.line_count > 200]

    print(f"Found {len(all_blocks)} total code blocks")
    print(f"Found {len(large_blocks)} blocks >200 lines (critical)")
    print()

    if not large_blocks:
        print("No large blocks to reduce!")
        return {
            'total_blocks': len(all_blocks),
            'large_blocks': 0,
            'reduced': 0,
            'extracted': 0
        }

    # Sort by line number (process from end to start to preserve line numbers)
    large_blocks_sorted = sorted(large_blocks, key=lambda b: b.start_line, reverse=True)

    stats = {
        'total_blocks': len(all_blocks),
        'large_blocks': len(large_blocks),
        'reduced': 0,
        'extracted': 0,
        'strategies': {},
        'files_created': []
    }

    base_dir = guide_path.parent.parent  # Go up from research/ to project root

    # Process each large block
    for idx, block in enumerate(large_blocks_sorted, 1):
        strategy = determine_reduction_strategy(block)
        stats['strategies'][strategy] = stats['strategies'].get(strategy, 0) + 1

        print(f"[{idx}/{len(large_blocks)}] Line {block.start_line}: {block.line_count} lines")
        print(f"    Section: {block.section_name[:60]}")
        print(f"    Strategy: {strategy}")

        # Reduce the block
        reduced_content, extracted_file = reduce_block(block, base_dir, idx)

        if extracted_file:
            stats['extracted'] += 1
            stats['files_created'].append(extracted_file)
            print(f"    → Extracted to: {extracted_file}")

        # Calculate reduction
        original_lines = block.line_count
        reduced_lines = len(reduced_content.split('\n'))
        reduction_pct = ((original_lines - reduced_lines) / original_lines) * 100

        print(f"    → Reduced: {original_lines} → {reduced_lines} lines ({reduction_pct:.1f}% reduction)")

        if not dry_run:
            # Replace in content
            # Find exact block boundaries
            block_start_idx = block.start_line - 2  # Account for ``` line
            block_end_idx = block.end_line  # Already points after closing ```

            # Build replacement
            if extracted_file:
                replacement_lines = [
                    f"```{block.language}",
                    generate_file_reference(block, extracted_file).strip(),
                    "",
                    reduced_content,
                    "```"
                ]
            else:
                replacement_lines = [
                    f"```{block.language}",
                    reduced_content,
                    "```"
                ]

            # Replace in lines array
            lines[block_start_idx:block_end_idx] = replacement_lines

        stats['reduced'] += 1
        print()

    if not dry_run:
        # Write back to file
        new_content = '\n'.join(lines)

        # Create backup
        backup_path = guide_path.parent / f"{guide_path.stem}_backup.md"
        shutil.copy2(guide_path, backup_path)
        print(f"Created backup: {backup_path}")

        # Write modified guide
        guide_path.write_text(new_content, encoding='utf-8')
        print(f"Updated guide: {guide_path}")
    else:
        print("DRY RUN - No files modified")

    return stats


def print_summary(stats: Dict):
    """Print summary statistics."""
    print("\n" + "=" * 70)
    print("REDUCTION SUMMARY")
    print("=" * 70)
    print(f"Total code blocks: {stats['total_blocks']}")
    print(f"Large blocks (>200 lines): {stats['large_blocks']}")
    print(f"Blocks reduced: {stats['reduced']}")
    print(f"Implementations extracted: {stats['extracted']}")
    print()

    print("Strategies used:")
    for strategy, count in sorted(stats['strategies'].items(), key=lambda x: x[1], reverse=True):
        print(f"  - {strategy}: {count}")
    print()

    if stats['files_created']:
        print(f"Files created ({len(stats['files_created'])}):")
        for file_path in stats['files_created']:
            print(f"  - {file_path}")
        print()


def main(guide_path: str, dry_run: bool = False):
    """Main entry point."""
    path = Path(guide_path)

    if not path.exists():
        print(f"Error: File not found: {guide_path}", file=sys.stderr)
        sys.exit(1)

    # Process guide
    stats = process_guide(path, dry_run=dry_run)

    # Print summary
    print_summary(stats)

    # Next steps
    print("=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print("1. Review the reduced blocks in the guide")
    print("2. Run the critic to verify improvements:")
    print(f"   python code/scripts/guide_critic.py {guide_path}")
    print()

    if stats['reduced'] > 0:
        print(f"Expected result: 0 blocks >200 lines, <5 blocks >100 lines")
        print()
        return 0
    else:
        print("No blocks needed reduction!")
        return 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python reduce_large_blocks.py [path/to/guide.md] [--dry-run]")
        print("\nExample:")
        print("  python reduce_large_blocks.py research/04-assembled-guide-MASTER.md")
        print("  python reduce_large_blocks.py research/04-assembled-guide-MASTER.md --dry-run")
        sys.exit(1)

    dry_run = "--dry-run" in sys.argv
    guide_path = [arg for arg in sys.argv[1:] if arg != "--dry-run"][0]

    sys.exit(main(guide_path, dry_run))
