# ReAct (Reasoning + Acting) Pattern

## Overview

ReAct interleaves reasoning (thinking) with action
execution (tool use), allowing the agent to adaptively
use tools based on its reasoning.

## Examples

### basic_react.py
Simple ReAct loop with calculator and search tools.

```bash
python basic_react.py
```

**Expected behavior:**
- Shows Thought → Action → Observation cycles
- Uses appropriate tools (calculator, search)
- Arrives at final answer

## Key Concepts

1. **Thought**: LLM reasons about what to do next
2. **Action**: LLM decides which tool to use and how
3. **Observation**: Tool result fed back to LLM
4. **Loop**: Continue until answer found

## When to Use

- ✅ Tasks requiring external tools (APIs, search,
     calculators)
- ✅ Problems needing adaptive tool selection
- ✅ Multi-step tasks with uncertainty
- ✅ When transparency (showing reasoning) matters

## When NOT to Use

- ❌ No tools needed (use simple prompting)
- ❌ Fixed, known workflow (use sequential pattern)
- ❌ Cost/latency critical (multiple LLM calls)

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
02-react.md`
