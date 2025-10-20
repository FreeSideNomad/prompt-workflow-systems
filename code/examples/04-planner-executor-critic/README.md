# Planner-Executor-Critic (PEC) Pattern

## Overview

PEC separates concerns into three specialized roles:
- **Planner**: Creates strategy to achieve goal
- **Executor**: Implements the plan
- **Critic**: Evaluates and suggests improvements

This separation enables iterative refinement and
higher-quality outputs.

## Examples

### basic_pec.py
Full PEC workflow for writing a product description.

```bash
python basic_pec.py
```

**Expected behavior:**
- Creates a detailed plan
- Executes plan to generate output
- Critiques output with score
- Refines based on feedback
- Iterates until target score reached

## Key Concepts

1. **Role separation**: Each role has distinct
   responsibilities
2. **Iterative improvement**: Critique → Refine loop
3. **Quality threshold**: Stop when score is high
   enough
4. **Transparency**: See all phases of workflow

## When to Use

- ✅ Complex creative tasks (writing, design briefs)
- ✅ Quality-critical outputs (reports, proposals)
- ✅ Tasks benefiting from multiple perspectives
- ✅ When iterative refinement improves results

## When NOT to Use

- ❌ Simple lookups or calculations
- ❌ Real-time/latency-critical applications
- ❌ When first draft is usually sufficient
- ❌ Cost-sensitive scenarios (3+ LLM calls)

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
04-planner-executor-critic.md`
