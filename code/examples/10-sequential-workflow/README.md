# Sequential Workflow Pattern

## Overview

The Sequential Workflow pattern structures complex tasks
as a linear sequence of specialized processing steps,
where each step transforms the output of the previous
step, creating a predictable and maintainable pipeline.

## Examples

### basic_sequential_workflow.py
Demonstrates a research report pipeline with multiple
sequential steps.

```bash
python basic_sequential_workflow.py
```

**Expected behavior:**
- Each step processes output from previous step
- Clear linear flow through the pipeline
- Final output combines work from all steps

## Key Concepts

1. **Pipeline**: Orchestrates sequential step execution
2. **Steps**: Specialized processing units with single
   responsibility
3. **State**: Accumulates outputs from each step as
   context

## When to Use

- Tasks requiring multiple distinct processing phases
- Need for clear, maintainable workflow structure
- Each step has single, well-defined responsibility
- Steps must execute in specific order

## When NOT to Use

- Need for conditional branching or loops
- Steps can execute in parallel (use Orchestrator)
- Simple single-step tasks
- Dynamic workflows with variable step counts

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
10-sequential-workflow.md`
