# Self-Consistency Pattern

## Overview

Self-Consistency improves reliability by generating
multiple independent reasoning paths for the same problem,
then selecting the most consistent answer through
majority voting, reducing single-path errors.

## Examples

### basic_self_consistency.py
Math word problems with multiple reasoning paths
and voting.

```bash
python basic_self_consistency.py
```

**Expected behavior:**
- Generates N independent solutions (default 5)
- Shows reasoning path for each attempt
- Extracts final answer from each path
- Performs majority voting
- Returns most common answer with confidence

## Key Concepts

1. **Multiple Sampling**: Generate N independent paths
2. **Diversity**: Use temperature > 0 for variety
3. **Voting**: Count answer frequencies
4. **Confidence**: Majority percentage

## When to Use

- ✅ Accuracy is critical (math, logic, medical)
- ✅ Complex multi-step reasoning
- ✅ Deterministic answer exists
- ✅ Can afford extra compute (N× cost)

## When NOT to Use

- ❌ Creative/open-ended tasks (no correct answer)
- ❌ Extremely tight latency requirements
- ❌ Very limited budget
- ❌ Subjective questions

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
05-self-consistency.md`
