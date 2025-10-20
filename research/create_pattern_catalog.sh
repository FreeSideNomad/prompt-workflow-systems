#!/bin/bash
# Create self-contained Pattern Catalog section

OUTPUT="research/04a-pattern-catalog-complete.md"

cat > "$OUTPUT" << 'HEADER'
# Section 4: Complete Pattern Catalog

This section contains the complete documentation for all 15 patterns referenced throughout the guide. Each pattern is documented in Gang-of-Four format with Intent, Motivation, Structure, Implementation, Known Uses, and Trade-off Analysis.

**Organization:**

- **Reasoning Patterns (5):** Chain-of-Thought, ReAct, Tree-of-Thoughts, Self-Consistency, Reflexion
- **Orchestration Patterns (6):** Planner-Executor-Critic, Sequential Workflow, Prompt Chaining, Orchestrator-Worker, Hierarchical Workflow, Routing
- **Capability Patterns (4):** Clarifier-Loop, Modular Skills, Memory Patterns, Vector Store RAG

---

HEADER

# Add all patterns in order
echo "## 4.1 Reasoning Patterns" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.1.1 Chain-of-Thought (CoT)" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/01-chain-of-thought.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.1.2 ReAct (Reasoning + Acting)" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/02-react.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.1.3 Tree-of-Thoughts" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/03-tree-of-thoughts.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.1.4 Self-Consistency" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/05-self-consistency.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.1.5 Reflexion" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/06-reflexion.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "## 4.2 Orchestration Patterns" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.2.1 Planner-Executor-Critic" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/04-planner-executor-critic.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.2.2 Sequential Workflow" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/10-sequential-workflow.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.2.3 Prompt Chaining" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/11-prompt-chaining.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.2.4 Orchestrator-Worker" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/09-orchestrator-worker.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.2.5 Hierarchical Workflow" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/15-hierarchical-workflow.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.2.6 Routing" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/12-routing.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "## 4.3 Capability Patterns" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.3.1 Clarifier-Loop" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/07-clarifier-loop.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.3.2 Modular Prompt Packs (Skills)" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/08-modular-prompt-packs-skills.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.3.3 Memory Patterns" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/13-memory-patterns.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"
echo "---" >> "$OUTPUT"
echo "" >> "$OUTPUT"

echo "### 4.3.4 Vector Store RAG" >> "$OUTPUT"
echo "" >> "$OUTPUT"
cat "research/03a-patterns-gof-formatted/14-vector-store-rag.md" >> "$OUTPUT"
echo "" >> "$OUTPUT"

cat >> "$OUTPUT" << 'FOOTER'

---

**End of Pattern Catalog**

All 15 patterns are now documented inline. For quick reference summaries, see Section 9 Appendices. For practical applications, see Section 6 Case Studies.

FOOTER

echo "Pattern Catalog created at: $OUTPUT"
wc -l "$OUTPUT"
