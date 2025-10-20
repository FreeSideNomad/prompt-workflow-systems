# Modular Prompt Packs (Skills) Pattern

## Overview

Modular Prompt Packs enable reusable, composable, and
portable agent capabilities through self-contained
folders of instructions and resources that can be
dynamically loaded and combined, allowing agents to
specialize on-demand without retraining.

## Examples

### basic_skills.py
Demonstrates loading and using modular skills for
different tasks.

```bash
python basic_skills.py
```

**Expected behavior:**
- Discovers available skills
- Loads relevant skills for task
- Combines multiple skills when needed
- Shows how skills enhance agent capabilities

## Key Concepts

1. **Skill Definition**: SKILL.md with instructions
2. **Progressive Disclosure**: Load only when needed
3. **Composability**: Skills work together
4. **Portability**: Same skill across platforms

## When to Use

- ✅ Multiple specialized capabilities needed
- ✅ Want reusability across projects
- ✅ Team collaboration on capabilities
- ✅ Dynamic loading beneficial
- ✅ Combination of skills valuable

## When NOT to Use

- ❌ Single, simple task only
- ❌ Highly contextual, can't generalize
- ❌ Tightly coupled capabilities
- ❌ Requirements change too fast

## Skill Structure

```
skill-name/
├── SKILL.md              # Required: Definition
│   ├── YAML Frontmatter  # name, description
│   └── Markdown Body     # Instructions, examples
└── resources/            # Optional: Supporting files
```

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
08-modular-prompt-packs-skills.md`
