# Tree-of-Thoughts (ToT) Pattern

## Overview

Tree-of-Thoughts enables deliberate problem-solving by
exploring multiple reasoning paths in a tree structure,
allowing the model to evaluate different approaches,
backtrack from dead ends, and systematically search
through the solution space.

## Examples

### basic_tot.py
Simple ToT implementation with beam search for
creative writing tasks.

```bash
python basic_tot.py
```

**Expected behavior:**
- Generates multiple candidate thoughts at each step
- Evaluates each thought with a score
- Keeps top-k thoughts (beam search)
- Shows the reasoning tree structure
- Produces higher quality output than linear CoT

## Key Concepts

1. **Branching**: Generate k options at each step
2. **Evaluation**: Score each option for quality
3. **Beam Search**: Keep top b best paths
4. **Backtracking**: Can recover from poor choices

## When to Use

- ✅ Creative tasks with constraints
- ✅ Strategic planning and puzzle solving
- ✅ Quality matters more than speed
- ✅ Multiple valid approaches exist

## When NOT to Use

- ❌ Single clear path exists
- ❌ Speed is critical (expensive pattern)
- ❌ Cannot evaluate intermediate steps
- ❌ Simple queries

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
03-tree-of-thoughts.md`
