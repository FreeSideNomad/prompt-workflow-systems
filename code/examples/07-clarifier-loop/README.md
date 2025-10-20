# Clarifier-Loop Pattern

## Overview

The Clarifier-Loop enables iterative quality improvement
by pairing a generator agent with an evaluator agent in
a feedback loop, where the evaluator provides specific
critiques that the generator uses to progressively
refine outputs until quality criteria are met.

## Examples

### basic_clarifier_loop.py
Document generation with iterative refinement based
on evaluator feedback.

```bash
python basic_clarifier_loop.py
```

**Expected behavior:**
- Generator creates initial draft
- Evaluator reviews against quality criteria
- Evaluator provides specific feedback
- Generator revises based on feedback
- Loop continues until approval or max iterations

## Key Concepts

1. **Generator-Evaluator Pair**: Separation of concerns
2. **Specific Feedback**: Actionable critique
3. **Iterative Refinement**: Progressive improvement
4. **Quality Criteria**: Clear evaluation rubric

## When to Use

- ✅ Quality criteria are clear
- ✅ Iterative refinement valuable
- ✅ Specific feedback needed
- ✅ Multiple quality dimensions
- ✅ Can afford 2-4 iterations

## When NOT to Use

- ❌ Single-pass sufficient
- ❌ No clear quality criteria
- ❌ Extremely tight latency
- ❌ Simple pass/fail evaluation

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
07-clarifier-loop.md`
