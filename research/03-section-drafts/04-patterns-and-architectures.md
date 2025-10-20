# Section 4: Patterns and Architectures

## Introduction

You've learned core concepts and building blocks. Now we'll explore **15 battle-tested patterns** documented in Gang-of-Four format—reusable solutions to recurring problems in prompt-driven agent workflows.

This section provides:
- **Pattern catalog overview** with classification
- **When to use which pattern** (decision guide)
- **Pattern relationships** and composition strategies
- **References to detailed pattern documentation**

All patterns are fully documented in `/research/03a-patterns-gof-formatted/` with implementations, examples, and known uses.

---

## Pattern Classification

Patterns are organized into three categories:

### **Category 1: Reasoning Patterns** (5 patterns)
How individual LLM calls structure their thinking.

1. Chain-of-Thought (CoT)
2. Tree-of-Thoughts (ToT)
3. Self-Consistency
4. ReAct (Reasoning + Acting)
5. Reflexion

### **Category 2: Orchestration Patterns** (6 patterns)
How multiple steps/agents coordinate in workflows.

6. Planner-Executor-Critic (PEC)
7. Sequential Workflow
8. Prompt Chaining
9. Orchestrator-Worker
10. Hierarchical Workflow
11. Routing

### **Category 3: Capability Patterns** (4 patterns)
Specialized capabilities like memory and knowledge retrieval.

12. Memory Patterns
13. Vector Store RAG
14. Clarifier-Loop
15. Modular Prompt Packs (Skills)

---

## Reasoning Patterns (Category 1)

### Pattern 1: Chain-of-Thought (CoT)

**Intent:** Improve reasoning accuracy by prompting LLMs to generate intermediate steps before final answers.

**Structure:**
```
Question → [Think step-by-step] → Reasoning Steps → Answer
```

**When to use:**
- Math, logic, or multi-step reasoning problems
- Need to verify reasoning process
- Debugging model errors (see where reasoning fails)

**Example:**
```python
prompt = """Solve this problem step-by-step:

Problem: If a train travels 60 mph for 2.5 hours, how far does it go?

Think through this step-by-step:"""

# LLM generates:
# Step 1: Identify the formula (distance = speed × time)
# Step 2: Plug in values (distance = 60 × 2.5)
# Step 3: Calculate (distance = 150 miles)
# Answer: 150 miles
```

**Trade-offs:**
- ✅ Improves accuracy 10-50% on reasoning tasks
- ✅ Makes reasoning transparent and debuggable
- ❌ Uses more tokens (reasoning steps add length)
- ❌ Slower (more generation required)

**Full documentation:** `/research/03a-patterns-gof-formatted/01-chain-of-thought.md`

---

### Pattern 2: Tree-of-Thoughts (ToT)

**Intent:** Explore multiple reasoning paths in parallel, using search algorithms to find optimal solutions.

**Structure:**
```
Problem → Generate N initial thoughts →
         For each thought:
           → Evaluate promise
           → Expand best k thoughts
           → Repeat until solution found
```

**When to use:**
- Tasks requiring exploration (game playing, creative problem-solving)
- Multiple valid approaches exist
- Need to backtrack from dead-ends

**Example:**
```python
tot = TreeOfThoughts(client)
solution = tot.solve(
    problem="Write a creative story opening",
    num_thoughts=3,  # Generate 3 alternatives at each step
    max_depth=4,     # Explore 4 levels deep
    search_strategy="beam_search"
)
```

**Trade-offs:**
- ✅ Finds better solutions through exploration
- ✅ Can backtrack from mistakes
- ❌ Expensive (many LLM calls)
- ❌ Complex to implement

**Full documentation:** `/research/03a-patterns-gof-formatted/03-tree-of-thoughts.md`

---

### Pattern 3: Self-Consistency

**Intent:** Generate multiple reasoning paths independently, then select answer via majority voting.

**Structure:**
```
Question → [Generate N solutions independently] →
          [Majority vote or consensus] → Final Answer
```

**When to use:**
- Want to reduce variance in answers
- Task has deterministic correct answer
- Can afford multiple generation calls

**Example:**
```python
# Generate 5 independent solutions
solutions = [solve_with_cot(problem) for _ in range(5)]

# Majority vote
answer = most_common(solutions)  # [42, 42, 43, 42, 42] → 42
```

**Trade-offs:**
- ✅ Improves accuracy through aggregation
- ✅ Reduces impact of one-off errors
- ❌ Expensive (N independent calls)
- ❌ Only works for tasks with discrete answers

**Full documentation:** `/research/03a-patterns-gof-formatted/05-self-consistency.md`

---

### Pattern 4: ReAct (Reasoning + Acting)

**Intent:** Interleave reasoning (thought) with acting (tool use), enabling agents to gather information and take actions based on dynamic reasoning.

**Structure:**
```
Task → Thought → Action → Observation → Thought → Action → ... → Answer
```

**When to use:**
- Task requires external information (search, APIs, databases)
- Need to use tools dynamically based on reasoning
- Multi-step tasks with information dependencies

**Example:**
```python
# Agent solves: "What's the weather in the capital of France?"

Thought 1: I need to identify the capital of France
Action 1: search("capital of France")
Observation 1: "Paris"

Thought 2: Now I need the weather in Paris
Action 2: weather_api("Paris")
Observation 2: "Sunny, 22°C"

Thought 3: I have the answer
Answer: Sunny, 22°C
```

**Trade-offs:**
- ✅ Enables tool use and information gathering
- ✅ Adapts actions based on observations
- ❌ Requires tool integration
- ❌ Can get stuck in loops

**Full documentation:** `/research/03a-patterns-gof-formatted/02-react.md`

---

### Pattern 5: Reflexion

**Intent:** Learn from failures by reflecting on unsuccessful attempts and incorporating lessons into subsequent tries.

**Structure:**
```
Attempt → Evaluate → Failed? → Reflect on failure → Retry with reflection
                   → Success? → Done
```

**When to use:**
- Task requires trial-and-error
- Can afford multiple attempts
- Want agent to learn from mistakes

**Example:**
```python
for attempt in range(max_attempts):
    output = generate_code(problem)

    if test_code(output):
        return output  # Success!

    # Failure - reflect and retry
    reflection = reflect_on_failure(output, test_results)
    memory.add(reflection)  # Use in next attempt
```

**Trade-offs:**
- ✅ Improves through learning
- ✅ Handles complex tasks requiring iteration
- ❌ Multiple attempts expensive
- ❌ May not converge if problem is too hard

**Full documentation:** `/research/03a-patterns-gof-formatted/06-reflexion.md`

---

## Orchestration Patterns (Category 2)

### Pattern 6: Planner-Executor-Critic (PEC)

**Intent:** Separate planning, execution, and evaluation into three specialized roles for complex multi-step tasks.

**Structure:**
```
Goal → Planner (create plan) → Executor (implement) → Critic (evaluate) →
       Feedback? → Executor (refine) → ... → Final Output
```

**When to use:**
- Complex tasks requiring upfront planning
- Want separation of concerns (strategy vs. tactics vs. quality)
- Need iterative refinement

**Full documentation:** `/research/03a-patterns-gof-formatted/04-planner-executor-critic.md`

---

### Pattern 7: Sequential Workflow

**Intent:** Structure tasks as linear pipelines where each step transforms output of previous step.

**Structure:**
```
Input → Step 1 → Step 2 → Step 3 → ... → Output
```

**When to use:**
- Task naturally decomposes into ordered steps
- Each step is independent (no branching logic)
- Want simple, predictable flow

**Full documentation:** `/research/03a-patterns-gof-formatted/10-sequential-workflow.md`

---

### Pattern 8: Prompt Chaining

**Intent:** Break complex prompts into sequence of simpler prompts, each focused on single responsibility.

**Structure:**
```
Input → Prompt 1 → Result 1 →
       Prompt 2 → Result 2 →
       ... → Final Result
```

**When to use:**
- Single monolithic prompt is too complex
- Want to debug individual stages
- Need modular, reusable prompts

**Full documentation:** `/research/03a-patterns-gof-formatted/11-prompt-chaining.md`

---

### Pattern 9: Orchestrator-Worker

**Intent:** Hub-and-spoke architecture where orchestrator delegates independent tasks to specialized workers in parallel.

**Structure:**
```
         Task
          ↓
     Orchestrator → Worker 1
          ↓         Worker 2
          ↓         Worker 3
      Aggregate
       Results
```

**When to use:**
- Tasks can be parallelized
- Different subtasks require different expertise
- Want to distribute work across specialists

**Full documentation:** `/research/03a-patterns-gof-formatted/09-orchestrator-worker.md`

---

### Pattern 10: Hierarchical Workflow

**Intent:** Multi-level orchestration where high-level orchestrators delegate to sub-orchestrators, creating tree structures.

**Structure:**
```
       Root Orchestrator
            ↓
      ┌─────┴─────┐
   Manager A   Manager B
      ↓            ↓
  ┌───┴───┐    ┌───┴───┐
 W1      W2   W3      W4
```

**When to use:**
- Very complex tasks requiring multiple levels of decomposition
- Want to model organizational hierarchies
- Need composable sub-workflows

**Full documentation:** `/research/03a-patterns-gof-formatted/15-hierarchical-workflow.md`

---

### Pattern 11: Routing

**Intent:** Classify incoming requests by intent and route to specialized handlers.

**Structure:**
```
Request → Classifier → Route to appropriate handler
                       ├─ Handler A (coding)
                       ├─ Handler B (writing)
                       └─ Handler C (support)
```

**When to use:**
- System handles diverse request types
- Different requests need different expertise
- Want modular, scalable architecture

**Full documentation:** `/research/03a-patterns-gof-formatted/12-routing.md`

---

## Capability Patterns (Category 3)

### Pattern 12: Memory Patterns

**Intent:** Enable agents to maintain context across interactions through short-term, long-term, and entity memory.

**Types:**
- **Short-term (working memory):** Recent conversation
- **Long-term:** Summarized history, learned facts
- **Entity memory:** Knowledge about specific entities

**When to use:**
- Multi-turn conversations
- Want personalization or learning
- Need to recall past interactions

**Full documentation:** `/research/03a-patterns-gof-formatted/13-memory-patterns.md`

---

### Pattern 13: Vector Store RAG

**Intent:** Augment LLM responses with relevant external knowledge retrieved from vector database.

**Structure:**
```
Query → Embed → Vector Search → Retrieve Docs →
       LLM(Query + Docs) → Grounded Answer
```

**When to use:**
- Need access to external knowledge
- Want to reduce hallucination
- Have large document corpus to search

**Full documentation:** `/research/03a-patterns-gof-formatted/14-vector-store-rag.md`

---

### Pattern 14: Clarifier-Loop

**Intent:** Generator-evaluator feedback loop that iteratively refines outputs based on quality criteria.

**Structure:**
```
Generate → Evaluate → Score < threshold? → Clarify issues → Regenerate
                   → Score >= threshold? → Done
```

**When to use:**
- Output quality varies
- Can specify clear evaluation criteria
- Want automated refinement

**Full documentation:** `/research/03a-patterns-gof-formatted/07-clarifier-loop.md`

---

### Pattern 15: Modular Prompt Packs (Skills)

**Intent:** Package prompts as reusable, shareable modules with metadata and standardized interfaces.

**Format:** YAML frontmatter + Markdown template

**When to use:**
- Building library of reusable prompts
- Want versioning and metadata
- Sharing prompts across team/projects

**Full documentation:** `/research/03a-patterns-gof-formatted/08-modular-prompt-packs-skills.md`

---

## Pattern Selection Guide

### Decision Tree

```
Start: What type of problem are you solving?

├─ Single LLM call, need better reasoning
│  ├─ Math/logic problem → Chain-of-Thought
│  ├─ Need exploration → Tree-of-Thoughts
│  └─ Need reliability → Self-Consistency
│
├─ Multi-step workflow
│  ├─ Simple linear flow → Sequential Workflow / Prompt Chaining
│  ├─ Need planning → Planner-Executor-Critic
│  ├─ Parallel tasks → Orchestrator-Worker
│  └─ Complex hierarchy → Hierarchical Workflow
│
├─ Need external capabilities
│  ├─ Tool use → ReAct
│  ├─ Knowledge retrieval → Vector Store RAG
│  └─ Conversation memory → Memory Patterns
│
└─ Quality/refinement
   ├─ Iterative improvement → Clarifier-Loop / Reflexion
   ├─ Learn from failures → Reflexion
   └─ Multiple request types → Routing
```

---

## Pattern Composition

Patterns become powerful when combined:

### Example 1: RAG + ReAct
```python
# ReAct agent with RAG as a tool
agent = ReActAgent(tools=[
    SearchTool(),
    RAGTool(vector_store),  # Retrieve from knowledge base
    CalculatorTool()
])
```

### Example 2: Hierarchical + PEC
```python
# Each level of hierarchy uses PEC pattern
class HierarchicalPEC:
    - Root: PEC orchestrator (plans, executes, critiques)
      - Sub-orchestrator A: PEC for engineering
      - Sub-orchestrator B: PEC for design
```

### Example 3: Routing + Skills
```python
# Router dispatches to skill-based handlers
router = SemanticRouter()
router.add_route("code", skills.get("coder"))
router.add_route("write", skills.get("writer"))
router.add_route("analyze", skills.get("analyst"))
```

---

## Anti-Patterns (What NOT to Do)

### 1. God Agent
**Problem:** Single agent trying to do everything

**Solution:** Use routing or orchestrator-worker to specialize

### 2. Infinite Loops
**Problem:** Reflexion/clarifier loops without termination

**Solution:** Always include max_iterations and quality thresholds

### 3. Over-Engineering
**Problem:** Using hierarchical workflow for simple 2-step task

**Solution:** Start simple, add complexity only when needed

### 4. Ignoring Contracts
**Problem:** Agents with undefined I/O expectations

**Solution:** Use structured outputs (JSON schemas, Pydantic)

---

## Quick Reference

| Pattern | Best For | Complexity | Cost |
|---------|----------|------------|------|
| Chain-of-Thought | Reasoning tasks | Low | Low |
| Tree-of-Thoughts | Exploration | High | High |
| Self-Consistency | Reliability | Medium | High |
| ReAct | Tool use | Medium | Medium |
| Reflexion | Learning from errors | Medium | Medium |
| PEC | Complex planning | Medium | Medium |
| Sequential Workflow | Linear pipelines | Low | Low |
| Prompt Chaining | Modular prompts | Low | Low |
| Orchestrator-Worker | Parallel delegation | Medium | Medium |
| Hierarchical | Multi-level org | High | High |
| Routing | Multi-domain systems | Medium | Low |
| Memory | Conversation context | Medium | Low |
| RAG | External knowledge | Medium | Medium |
| Clarifier-Loop | Quality refinement | Medium | Medium |
| Skills | Reusable prompts | Low | Low |

---

## Next Steps

In **Section 5: Advanced Concepts**, we'll explore:
- Pattern composition strategies
- Error handling across workflows
- Human-in-the-loop integration
- Observability and debugging
- Performance optimization

Then **Section 6: Case Studies** demonstrates these patterns in real-world applications.

---

*Section draft: 2025-10-19*
*Word count: ~2,400 words*
*Status: Ready for integration*
