# Section 5: Advanced Concepts

## Introduction

You've mastered individual patterns. Now we'll explore advanced techniques for building production-grade agent systems:

1. **Pattern Composition:** Combining patterns into sophisticated architectures
2. **Error Handling:** Graceful failure management across workflows
3. **Human-in-the-Loop:** Integrating human oversight and intervention
4. **Observability:** Monitoring, logging, and debugging workflows
5. **Performance Optimization:** Reducing latency and cost

---

## 1. Pattern Composition

### Composing Multiple Patterns

Real systems combine patterns. Here are proven composition strategies:

#### Strategy 1: Nested Patterns

**Example: ReAct + RAG**

ReAct provides tool-use loop; RAG is one of the tools.

```python
class RAGTool:
    """RAG as a ReAct tool."""

    def __init__(self, vector_store):
        self.vector_store = vector_store

    def execute(self, query: str) -> str:
        # Retrieve relevant docs
        docs = self.vector_store.similarity_search(query, k=3)

        # Generate answer from docs
        context = "\n\n".join(docs)
        return llm(f"Answer based on:\n{context}\n\nQuestion: {query}")


# ReAct agent with RAG tool
agent = ReActAgent(tools=[
    SearchTool(),
    RAGTool(vector_store),
    CalculatorTool()
])

# Agent can now reason about when to use RAG vs. search
agent.solve("What does our internal documentation say about API rate limits?")
# → Thought: Need to check internal docs
# → Action: RAGTool("API rate limits")
# → Observation: [Retrieved answer]
```

#### Strategy 2: Sequential Pattern Chains

**Example: PEC + Reflexion**

```python
class PECWithReflexion:
    """PEC pattern with Reflexion for quality improvement."""

    def execute(self, goal: str, max_attempts: int = 3):
        reflections = []

        for attempt in range(max_attempts):
            # PEC workflow
            plan = self.planner.plan(goal)
            output = self.executor.execute(plan)
            critique = self.critic.critique(output)

            if critique["score"] >= 8:
                return output  # Success!

            # Reflexion: learn from failure
            reflection = self.generate_reflection(
                goal, plan, output, critique, reflections
            )
            reflections.append(reflection)

        return output  # Return best attempt
```

#### Strategy 3: Parallel Pattern Execution

**Example: Self-Consistency + ToT**

```python
# Generate multiple reasoning trees, select best via voting
trees = [
    TreeOfThoughts().solve(problem, strategy="beam_search")
    for _ in range(5)  # 5 independent trees
]

# Aggregate solutions
final_answer = majority_vote([tree.solution for tree in trees])
```

### Composition Anti-Patterns

**❌ Don't: Stack too many patterns**
```python
# Over-engineered for simple task
result = HierarchicalOrchestrator(
    PECOrchestrator(
        ReflexionAgent(
            ToTSolver(problem)
        )
    )
)
```

**✅ Do: Use minimum complexity needed**
```python
# Start simple
result = PromptChain().run(problem)

# Add complexity only if needed
if quality_insufficient:
    result = PECOrchestrator().run(problem)
```

---

## 2. Error Handling

### Error Types in Agent Workflows

1. **LLM errors:** Rate limits, timeouts, service errors
2. **Validation errors:** Output doesn't match schema
3. **Tool errors:** External API failures
4. **Logic errors:** Agent gets stuck in loops
5. **Quality errors:** Output is low quality but valid

### Retry Strategies

#### Exponential Backoff for LLM Calls

```python
import time
from typing import Optional

def llm_with_retry(prompt: str, max_retries: int = 3) -> Optional[str]:
    """Call LLM with exponential backoff."""

    for attempt in range(max_retries):
        try:
            response = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text

        except anthropic.RateLimitError:
            if attempt == max_retries - 1:
                raise  # Final attempt failed

            wait_time = 2 ** attempt  # 1s, 2s, 4s
            print(f"Rate limited. Waiting {wait_time}s...")
            time.sleep(wait_time)

        except anthropic.APIError as e:
            print(f"API error: {e}")
            if attempt == max_retries - 1:
                raise

    return None
```

#### Validation with Fallback

```python
def structured_output_with_fallback(prompt: str, schema: type[BaseModel]):
    """Get structured output with fallback to repair."""

    # Attempt 1: Direct generation
    response = llm(prompt + "\n\nRespond with valid JSON:")

    try:
        return schema.parse_raw(response)
    except ValidationError as e:
        # Attempt 2: Ask LLM to fix validation errors
        repair_prompt = f"""This JSON has errors:

{response}

Errors: {e}

Generate corrected JSON:"""

        fixed = llm(repair_prompt)
        return schema.parse_raw(fixed)
```

### Circuit Breakers

Prevent cascading failures by stopping execution after repeated errors.

```python
class CircuitBreaker:
    """Stops execution after threshold failures."""

    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half-open

    def call(self, func, *args, **kwargs):
        """Execute function with circuit breaker protection."""

        if self.state == "open":
            # Check if timeout elapsed
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "half-open"
            else:
                raise Exception("Circuit breaker is OPEN")

        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result

        except Exception as e:
            self.on_failure()
            raise

    def on_success(self):
        self.failures = 0
        self.state = "closed"

    def on_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()

        if self.failures >= self.failure_threshold:
            self.state = "open"
            print(f"Circuit breaker OPEN after {self.failures} failures")


# Usage
breaker = CircuitBreaker(failure_threshold=3)

for task in tasks:
    try:
        result = breaker.call(expensive_llm_operation, task)
    except Exception as e:
        print(f"Skipping task due to circuit breaker: {e}")
```

---

## 3. Human-in-the-Loop (HITL)

### When to Involve Humans

- **High-stakes decisions:** Financial transactions, medical advice
- **Ambiguity resolution:** Agent unsure how to proceed
- **Quality gates:** Human approval before final output
- **Learning signals:** Human feedback improves future performance

### LangGraph HITL Pattern

```python
from langgraph.graph import StateGraph
from langgraph.checkpoint.sqlite import SqliteSaver

class State(TypedDict):
    messages: List[str]
    human_approval_needed: bool
    approved: bool

def agent_node(state: State):
    # Agent generates output
    output = llm("Generate report")
    state["messages"].append(output)

    # Check if approval needed (e.g., high-stakes)
    if is_high_stakes(output):
        state["human_approval_needed"] = True

    return state

def human_approval_node(state: State):
    # This node waits for human input
    print("Output requires approval:")
    print(state["messages"][-1])

    # In production, send notification and wait for response
    state["approved"] = get_human_approval()  # Blocks until human responds

    return state

def should_get_approval(state: State):
    return "approval" if state.get("human_approval_needed") else "end"

# Build graph
workflow = StateGraph(State)
workflow.add_node("agent", agent_node)
workflow.add_node("approval", human_approval_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_get_approval, {
    "approval": "approval",
    "end": END
})
workflow.add_edge("approval", END)

# Compile with checkpointing (enables pause/resume)
app = workflow.compile(checkpointer=SqliteSaver.from_conn_string(":memory:"))

# Run workflow
config = {"configurable": {"thread_id": "1"}}
result = app.invoke({"messages": []}, config)

# If approval needed, workflow pauses and can be resumed after human input
```

### Approval Patterns

#### Pattern 1: Pre-Execution Approval

```python
def workflow_with_plan_approval(goal: str):
    # Generate plan
    plan = planner.plan(goal)

    # Human approves plan before execution
    if not human_approves(plan):
        revised_plan = human_revise(plan)
        plan = revised_plan

    # Execute approved plan
    return executor.execute(plan)
```

#### Pattern 2: Post-Execution Review

```python
def workflow_with_review(task: str):
    # Execute
    output = agent.execute(task)

    # Human review
    feedback = human_review(output)

    if feedback["approved"]:
        return output
    else:
        # Refine based on feedback
        return agent.refine(output, feedback["comments"])
```

---

## 4. Observability

### Logging Workflow Execution

```python
import logging
from datetime import datetime

class ObservableWorkflow:
    """Workflow with comprehensive logging."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.execution_log = []

    def log_step(self, step_name: str, input_data: Any, output_data: Any,
                 duration: float):
        """Log individual step execution."""

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "step": step_name,
            "input": str(input_data)[:200],  # Truncate for logging
            "output": str(output_data)[:200],
            "duration_ms": duration * 1000,
        }

        self.execution_log.append(log_entry)
        self.logger.info(f"Step {step_name} completed in {duration*1000:.0f}ms")

    def execute(self, goal: str):
        start = time.time()

        # Step 1: Plan
        step_start = time.time()
        plan = self.planner.plan(goal)
        self.log_step("plan", goal, plan, time.time() - step_start)

        # Step 2: Execute
        step_start = time.time()
        output = self.executor.execute(plan)
        self.log_step("execute", plan, output, time.time() - step_start)

        # Step 3: Critique
        step_start = time.time()
        critique = self.critic.critique(output)
        self.log_step("critique", output, critique, time.time() - step_start)

        total_duration = time.time() - start
        self.logger.info(f"Workflow completed in {total_duration:.2f}s")

        return output

    def get_execution_summary(self):
        """Get summary of execution."""
        return {
            "total_steps": len(self.execution_log),
            "total_duration": sum(s["duration_ms"] for s in self.execution_log),
            "steps": self.execution_log
        }
```

### Tracing with LangSmith

```python
from langsmith import Client
from langsmith.run_helpers import traceable

client = Client()

@traceable(name="planner_step")
def plan_with_tracing(goal: str):
    return planner.plan(goal)

@traceable(name="executor_step")
def execute_with_tracing(plan: str):
    return executor.execute(plan)

# LangSmith automatically traces execution, creating visual workflow diagrams
```

### Metrics to Track

- **Latency:** Time per step, total workflow time
- **Cost:** Tokens used, API calls made
- **Quality:** Critique scores, human feedback
- **Reliability:** Success rate, error frequency
- **Resource usage:** Memory, CPU, API quota

---

## 5. Performance Optimization

### Reduce Latency

#### Technique 1: Parallel Execution

```python
import asyncio

async def parallel_workers(tasks: List[str]):
    """Execute independent tasks in parallel."""

    async def worker(task):
        return await async_llm_call(task)

    results = await asyncio.gather(*[worker(task) for task in tasks])
    return results

# 3 tasks in parallel vs. sequential
# Sequential: 3 × 2s = 6s
# Parallel: max(2s, 2s, 2s) = 2s
```

#### Technique 2: Caching

```python
from functools import lru_cache
import hashlib

class CachedLLM:
    """LLM with response caching."""

    def __init__(self):
        self.cache = {}

    def call(self, prompt: str) -> str:
        # Hash prompt for cache key
        cache_key = hashlib.md5(prompt.encode()).hexdigest()

        if cache_key in self.cache:
            print("Cache hit!")
            return self.cache[cache_key]

        # Cache miss - call LLM
        response = llm(prompt)
        self.cache[cache_key] = response

        return response
```

#### Technique 3: Prompt Compression

```python
def compress_context(long_context: str, max_tokens: int = 1000) -> str:
    """Compress long context to fit token budget."""

    # Strategy 1: Summarize
    summary = llm(f"Summarize in {max_tokens} tokens:\n{long_context}")
    return summary

# Or use LLMLingua for learned compression
```

### Reduce Cost

#### Technique 1: Model Routing

```python
def smart_model_selection(task: str, complexity: str):
    """Route to appropriate model based on complexity."""

    if complexity == "simple":
        model = "claude-haiku-3-5"  # Faster, cheaper
    elif complexity == "medium":
        model = "claude-sonnet-4-5"
    else:
        model = "claude-opus-4"  # Most capable

    return llm(task, model=model)
```

#### Technique 2: Early Termination

```python
def execute_until_sufficient_quality(task: str, min_score: int = 7):
    """Stop as soon as quality threshold met."""

    for iteration in range(10):
        output = generate(task)
        score = evaluate(output)

        if score >= min_score:
            print(f"Quality met after {iteration+1} iterations")
            return output

    return output  # Return best attempt
```

---

## Summary

Advanced techniques for production systems:

1. **Composition:** Combine patterns strategically (nested, sequential, parallel)
2. **Error Handling:** Retries, circuit breakers, validation fallbacks
3. **HITL:** Integrate human oversight at decision points
4. **Observability:** Log execution, track metrics, enable debugging
5. **Optimization:** Parallelize, cache, compress, route smartly

---

## References

1. LangGraph. *Human-in-the-Loop.* https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/
2. LangSmith. *Tracing and Evaluation.* https://docs.smith.langchain.com/
3. Anthropic. *Prompt Caching.* https://docs.anthropic.com/claude/docs/prompt-caching

---

*Section draft: 2025-10-19*
*Word count: ~2,200 words*
*Status: Ready for integration*
