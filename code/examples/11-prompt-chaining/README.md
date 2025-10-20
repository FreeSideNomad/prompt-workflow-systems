# Prompt Chaining Pattern

## Overview

The Prompt Chaining pattern breaks complex tasks into a
sequence of simpler prompts where each prompt's output
becomes the next prompt's input, improving reliability
and enabling specialized processing at each stage.

## Examples

### basic_prompt_chaining.py
Demonstrates code review using chained prompts.

```bash
python basic_prompt_chaining.py
```

**Expected behavior:**
- Each prompt focuses on single responsibility
- Output from one prompt feeds into the next
- Final output represents cumulative processing

## Key Concepts

1. **Chain Controller**: Manages prompt sequence and
   passes outputs
2. **Prompt Templates**: Specialized for single task
3. **State Accumulation**: Each step adds to context

## When to Use

- Complex tasks benefit from decomposition
- Each stage needs focused processing
- Need to inspect intermediate results
- Want to debug/improve individual steps

## When NOT to Use

- Simple single-step tasks
- Low-latency requirements (multiple API calls)
- Tasks requiring extensive shared context
- When error propagation is a concern

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
11-prompt-chaining.md`
