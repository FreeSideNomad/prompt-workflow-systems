# Memory Patterns

## Overview

Memory Patterns enable agents to maintain conversation context,
accumulate knowledge over time, and recall relevant information
to improve coherence and task continuity across interactions.

## Examples

### basic_memory_patterns.py
Demonstrates three types of memory:
- Short-term (buffer) memory for recent conversation
- Summarization memory for compressing old messages
- Entity memory for tracking facts about specific entities

```bash
python basic_memory_patterns.py
```

**Expected behavior:**
- Maintains conversation context across multiple turns
- Remembers user information (name, preferences)
- Demonstrates memory buffer limits
- Shows summarization when buffer is full

## Key Concepts

1. **Short-term Memory**: Recent conversation messages
   bounded by token limits
2. **Long-term Memory**: Summaries of past sessions,
   persistent facts stored externally
3. **Entity Memory**: Structured information about
   specific entities (people, objects, etc.)

## When to Use

- ✅ Multi-turn conversations requiring context
- ✅ Personalized assistants learning user preferences
- ✅ Customer support needing conversation history
- ✅ Tasks requiring continuity across sessions
- ✅ Applications tracking entity information

## When NOT to Use

- ❌ Single-shot queries (no context needed)
- ❌ Stateless APIs where context isn't helpful
- ❌ Privacy-sensitive apps (storing conversation data)
- ❌ When token usage must be minimized

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
13-memory-patterns.md`
