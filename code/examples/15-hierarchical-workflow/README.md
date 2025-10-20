# Hierarchical Workflow Pattern

## Overview

Hierarchical Workflow structures complex workflows as
hierarchies of managers and workers, where high-level
orchestrators decompose tasks into subtasks, delegate to
specialized sub-orchestrators, and aggregate results,
enabling scalable multi-level agent systems.

## Examples

### basic_hierarchical_workflow.py
Multi-level task orchestration:
- Root orchestrator for top-level planning
- Sub-orchestrators for domain-specific tasks
- Worker agents for atomic task execution
- Result aggregation up the hierarchy

```bash
python basic_hierarchical_workflow.py
```

**Expected behavior:**
- Decomposes complex goal into subtasks
- Delegates to appropriate sub-orchestrators
- Workers execute specialized tasks
- Aggregates results from all levels

## Key Concepts

1. **Root Orchestrator**: Top-level task decomposition
   and final result aggregation
2. **Sub-Orchestrators**: Domain-specific managers
   coordinating specialized workers
3. **Workers**: Leaf-level executors for atomic tasks
4. **Hierarchy**: Tree structure enabling scalability

## When to Use

- ✅ Complex projects with multiple domains
- ✅ Tasks requiring different specializations
- ✅ Workflows mirroring org structures
- ✅ Scalability needs (too many workers for one
     orchestrator)
- ✅ Reusable sub-workflows across projects
- ✅ Clear separation of concerns needed

## When NOT to Use

- ❌ Simple sequential tasks (use Sequential Workflow)
- ❌ Single-domain problems (use Orchestrator-Worker)
- ❌ When latency is critical (multiple levels = delay)
- ❌ Small-scale problems (overhead not justified)

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
15-hierarchical-workflow.md`
