# Building Blocks Examples

This directory contains runnable examples demonstrating the four
essential building blocks for constructing agent workflows:

## Overview

1. **Roles** - Specialized agent personas
2. **Skills** - Modular, shareable prompt templates
3. **Contracts** - Structured input/output formats
4. **Ambiguity Handling** - Strategies for managing uncertainty

## Directory Structure

```
building-blocks/
├── roles/               # Specialized agent roles
├── skills/             # Prompt templates (Skills format)
├── contracts/          # Structured data contracts
├── ambiguity/          # Ambiguity handling strategies
└── complete_example.py # Full integration example
```

## Quick Start

All examples follow the same pattern:

```bash
# Set environment variables
export PROMPT_API_KEY="your-api-key"
export PROMPT_API_MODEL="claude-sonnet-4"

# Run any example
python roles/planner.py
python contracts/schema_validation.py
python complete_example.py
```

## Complete Integration Example

The `complete_example.py` demonstrates all building blocks
working together in a modular code assistant:

```bash
python complete_example.py
```

This example shows:
- Role specialization (Planner, Coder, Reviewer)
- Structured contracts with Pydantic validation
- Ambiguity detection and clarification
- Sensible defaults for parameters
- Full workflow orchestration

## Building Block Categories

### 1. Roles

Specialized agent personas that define:
- Identity and capabilities
- Responsibilities and constraints
- Focus and expertise

See: `roles/` directory

### 2. Skills

Modular prompt templates using Anthropic Skills format:
- YAML frontmatter with metadata
- Reusable, shareable, versionable
- Template variable substitution

See: `skills/` directory

### 3. Contracts

Structured input/output formats:
- TypedDict for basic contracts
- Pydantic for validation
- Multi-agent communication protocols

See: `contracts/` directory

### 4. Ambiguity Handling

Strategies for managing unclear inputs:
- Ask for clarification
- Apply sensible defaults
- Generate multiple interpretations

See: `ambiguity/` directory

## Learning Path

Recommended order for exploring examples:

1. Start with **roles/** to understand specialization
2. Explore **contracts/** for structured outputs
3. Learn **ambiguity/** handling strategies
4. Review **skills/** for reusable templates
5. Study **complete_example.py** for integration

## Related Documentation

- Master Guide: `research/04-assembled-guide-MASTER.md`
  (Section 3: Building Blocks)
- Pattern Catalog: `research/03a-patterns-gof-formatted/`
- Framework Comparison: `research/02a-framework-comparison.md`

## Notes

- All examples use the unified PromptClient abstraction
- Line length is limited to 70 characters
- Type hints and docstrings included throughout
- Examples are self-contained and runnable
