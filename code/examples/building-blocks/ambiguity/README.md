# Ambiguity Handling Examples

Strategies for managing unclear inputs and requirements.

## Overview

Real-world inputs are often ambiguous:
- "Summarize this" - How long? What format?
- "Fix the bug" - Which bug? How should it behave?
- "Make it better" - Better how? What criteria?

## Strategies

### 1. Ask for Clarification

**File:** `clarify_strategy.py`

When to use:
- Missing critical information
- Multiple valid interpretations
- User safety/security implications

Example:
```python
agent = ClarifyingAgent()
result = agent.process_with_clarification(
    "Create a function to process data"
)
# Agent detects ambiguity and asks questions
```

### 2. Use Sensible Defaults

**File:** `defaults_strategy.py`

When to use:
- Reasonable defaults exist
- Consequences of wrong guess are minor
- Can validate assumptions afterward

Example:
```python
agent = DefaultingAgent()
result = agent.process_with_defaults(
    "Write a sorting function",
    code_style="Google Python Style"
)
# Agent applies defaults for missing parameters
```

### 3. Generate Multiple Interpretations

**File:** `multiple_interpretations.py`

When to use:
- Multiple equally valid interpretations
- Creative or exploratory tasks
- User wants to compare options

Example:
```python
agent = MultiInterpretationAgent()
results = agent.process_ambiguous(
    "Sort the data",
    max_interpretations=3
)
# Agent generates 3 solutions for different
# interpretations
```

## Decision Guide

```
Is the input ambiguous?
├─ No → Proceed with execution
└─ Yes → What kind of ambiguity?
    ├─ Critical information missing?
    │   └─ Use Strategy 1: Ask for clarification
    ├─ Reasonable default exists?
    │   └─ Use Strategy 2: Apply defaults
    └─ Multiple valid approaches?
        └─ Use Strategy 3: Generate multiple
                          interpretations
```

## Anthropic's Guidelines

From "Building Effective Agents":

**Ask when:**
- Missing critical information
- Multiple valid interpretations with different outcomes
- User safety/security implications

**Assume when:**
- Reasonable defaults exist
- Consequences of wrong guess are minor
- You can validate assumptions afterward

## Implementation Patterns

### Clarification Pattern

```python
def process_with_clarification(task: str):
    # 1. Detect ambiguities
    has_ambiguities, questions = detect_ambiguities(task)

    # 2. If ambiguous, ask
    if has_ambiguities:
        return questions

    # 3. Otherwise, execute
    return execute_task(task)
```

### Defaults Pattern

```python
DEFAULTS = {
    "summary_length": "2-3 paragraphs",
    "code_style": "PEP 8",
    "output_format": "markdown"
}

def process_with_defaults(task: str, **overrides):
    params = {**DEFAULTS, **overrides}
    return execute_task(task, params)
```

### Multiple Interpretations Pattern

```python
def process_ambiguous(task: str):
    # 1. Identify interpretations
    interpretations = identify_interpretations(task)

    # 2. Generate solution for each
    results = []
    for interp in interpretations:
        solution = generate_for_interpretation(
            task, interp
        )
        results.append({
            "interpretation": interp,
            "solution": solution
        })

    # 3. Let user choose
    return results
```

## Running Examples

```bash
# Clarification strategy
python clarify_strategy.py

# Defaults strategy
python defaults_strategy.py

# Multiple interpretations
python multiple_interpretations.py
```

## Combining Strategies

You can combine strategies:

1. **Try defaults first, ask if needed**
```python
if has_critical_ambiguities(task):
    return ask_clarification(task)
else:
    return apply_defaults(task)
```

2. **Generate interpretations, ask user to pick**
```python
interpretations = generate_interpretations(task)
if len(interpretations) > 1:
    chosen = ask_user_to_pick(interpretations)
    return execute_with_interpretation(task, chosen)
```

3. **Apply defaults, then ask for confirmation**
```python
result = execute_with_defaults(task)
if needs_confirmation(result):
    return ask_for_confirmation(result)
return result
```

## Related Patterns

- Clarifier-Loop pattern
- ReAct pattern (for gathering information)
- Reflexion pattern (for learning from mistakes)

See: `research/03a-patterns-gof-formatted/`
