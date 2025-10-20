# Skills Examples

Modular prompt templates using Anthropic Skills format.

## Overview

Skills are reusable, shareable prompt templates with:
- YAML frontmatter for metadata
- Markdown body with template variables
- Standardized input/output contracts
- Version control and tagging

## Files

1. **skills_registry.py** - Skills management system
   - Load skills from directories
   - Discover skills by metadata
   - Render templates with variables
   - Find relevant skills for tasks

2. **sample-skills/** - Example skill definitions
   - code-reviewer/SKILL.md - Code review skill template

## Skill Anatomy

A SKILL.md file has two parts:

### 1. YAML Frontmatter

```yaml
---
name: skill_name
version: 1.0.0
description: Brief description
author: team-name
tags: [tag1, tag2]
inputs:
  - name: input_var
    type: string
    description: What this input is
outputs:
  - name: output_var
    type: object
    description: What this outputs
---
```

### 2. Markdown Body

```markdown
# Skill Title

You are an expert at {{domain}}.

## Your Task

Process {{input_data}} according to these rules:
1. Rule one
2. Rule two

## Output Format

Provide output as {{format}}.
```

## Using the Skills Registry

```python
from pathlib import Path
from skills_registry import SkillsRegistry

# Load all skills from directory
registry = SkillsRegistry(Path("./skills"))

# List available skills
print(registry.list_skills())

# Get specific skill
skill = registry.get_skill("code_reviewer")

# Render with variables
prompt = skill.render(
    code="def foo(): pass",
    language="Python"
)

# Find relevant skills
relevant = registry.find_relevant_skills(
    "Review Python code",
    max_skills=3
)
```

## Benefits

1. **Reusability** - Write once, use everywhere
2. **Shareability** - Package and distribute prompts
3. **Versioning** - Track changes over time
4. **Discoverability** - Metadata makes skills findable
5. **Testability** - Standardized format enables testing

## Creating New Skills

1. Create directory: `skills/my-skill/`
2. Create `SKILL.md` with frontmatter and body
3. Add template variables: `{{variable_name}}`
4. Test with registry

Example:

```bash
mkdir -p skills/data-analyst
cat > skills/data-analyst/SKILL.md << 'EOF'
---
name: data_analyst
version: 1.0.0
description: Analyzes datasets and provides insights
tags: [data, analysis, statistics]
---

# Data Analyst

You are an expert data analyst.

Analyze this dataset:
{{dataset}}

Focus on: {{focus_areas}}
EOF
```

## Running the Example

```bash
python skills_registry.py
```

Note: The example will create a sample skill if the
directory doesn't exist.

## Related Concepts

- Prompt Chaining pattern
- Template Pattern
- Modular Prompt Packs pattern

See: `research/03a-patterns-gof-formatted/`
