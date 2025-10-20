# Reflexion Pattern

## Overview

Reflexion enables language models to learn from
experience by adding an explicit reflection phase
after task execution, allowing the agent to critique
its own performance and improve strategies over
successive attempts without parameter updates.

## Examples

### basic_reflexion.py
Simple reflexion loop with task attempts, evaluation,
and learning from failures.

```bash
python basic_reflexion.py
```

**Expected behavior:**
- Attempts task
- Evaluates success/failure
- On failure: generates reflection on what went wrong
- Uses reflections to improve next attempt
- Shows learning across iterations

## Key Concepts

1. **Act → Evaluate → Reflect → Retry**
2. **Explicit Reflection**: Analyze why it failed
3. **Memory**: Store reflections for future attempts
4. **Improvement**: Each attempt learns from past

## When to Use

- ✅ Learning from failures is valuable
- ✅ Multiple attempts available
- ✅ Clear success criteria exist
- ✅ Complex problem-solving tasks
- ✅ Iterative refinement needed

## When NOT to Use

- ❌ One-shot tasks (no retry opportunity)
- ❌ Cannot evaluate success clearly
- ❌ Extremely simple tasks
- ❌ Perfect first-try expected

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
06-reflexion.md`
