# Orchestrator-Worker Pattern

## Overview

The Orchestrator-Worker pattern enables complex task
completion by decomposing work into subtasks managed by a
central orchestrator that delegates to specialized worker
agents, coordinates their outputs, and synthesizes results.

## Examples

### basic_orchestrator_worker.py
Demonstrates a research workflow with multiple specialized
workers.

```bash
python basic_orchestrator_worker.py
```

**Expected behavior:**
- Orchestrator decomposes complex task into subtasks
- Each worker handles specific subtask type
- Results are synthesized into cohesive output

## Key Concepts

1. **Orchestrator**: Central coordinator that breaks down
   tasks and delegates
2. **Workers**: Specialized agents for specific subtask
   types
3. **Synthesis**: Combining worker outputs into final
   result

## When to Use

- Complex tasks requiring diverse expertise
- Tasks that can be parallelized across workers
- Need for specialized processing at each step
- Modular, maintainable multi-agent systems

## When NOT to Use

- Simple, single-step tasks
- Tasks requiring tight sequential dependencies
- When coordination overhead exceeds benefits

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
09-orchestrator-worker.md`
