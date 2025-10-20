# Chain-of-Thought (CoT) Pattern

## Overview

Chain-of-Thought prompting encourages the LLM to show its
reasoning step-by-step, leading to more accurate results
on complex problems.

## Examples

### basic_cot.py
Simple arithmetic and multi-step reasoning problems.

```bash
python basic_cot.py
```

**Expected behavior:**
- Shows step-by-step reasoning
- Arrives at correct numerical answer
- Explains each calculation

### math_reasoning.py
More complex mathematical reasoning.

```bash
python math_reasoning.py
```

## Key Concepts

1. **Explicit prompting**: Ask the LLM to "think
   step-by-step"
2. **Intermediate steps**: The model shows its work
3. **Improved accuracy**: 10-50% better on complex
   problems

## When to Use

- ✅ Mathematical problems
- ✅ Logical reasoning tasks
- ✅ Multi-step problem solving
- ✅ Tasks requiring explanation

## When NOT to Use

- ❌ Simple lookups (no reasoning needed)
- ❌ Creative tasks (reasoning may constrain)
- ❌ When brevity is critical (adds tokens)

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
01-chain-of-thought.md`
