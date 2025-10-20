# Planner-Executor-Critic Pattern

## Pattern Name and Classification

**Name:** Planner-Executor-Critic (PEC)
**Classification:** Agent Workflow Orchestration Pattern
**Category:** Behavioral Pattern

---

## Intent

Decompose complex tasks into three specialized roles—planning, execution, and critique—enabling systematic task completion with explicit accountability, structured handoffs, and quality assurance through separation of concerns.

---

## Also Known As

- Plan-and-Execute Pattern
- Three-Role Agent Pattern
- Planner-Worker-Reviewer
- Think-Do-Check Pattern

---

## Motivation

### Problem Scenario

You're building an agent to help with software development tasks like:

> "Create a Python script that downloads stock prices for the last 30 days and generates a CSV report with daily returns."

**Problems with single-agent approaches:**

1. **ReAct (single agent):**
   - Agent plans AND executes in tight loop
   - May lose sight of overall strategy
   - Expensive: large model called after each action
   - No systematic quality review

2. **Direct execution:**
   - Jumps to coding without planning
   - Misses edge cases
   - No validation of approach

### Solution

Separate concerns into three specialized roles:

```
┌─────────────┐
│  PLANNER    │ "I'll break this into steps:
└─────────────┘  1. Find stock price API
      │          2. Implement date range query
      ↓          3. Calculate daily returns
┌─────────────┐  4. Write to CSV"
│  EXECUTOR   │ [Executes each step with tools]
└─────────────┘  "Step 1 complete: using yfinance API"
      │          "Step 2 complete: got 30 days data"
      ↓          ...
┌─────────────┐
│   CRITIC    │ "Review: Missing error handling for
└─────────────┘  API failures. Add try-catch blocks."
```

**Benefits:**
- **Planner:** Can use smaller, faster model focused on strategy
- **Executor:** Handles detailed implementation with tools
- **Critic:** Ensures quality before delivering to user

---

## Applicability

Use Planner-Executor-Critic when:

- **Complex multi-step tasks:** Require breaking down into subtasks
- **Quality is critical:** Need validation before delivery
- **Cost optimization important:** Can use smaller models for sub-tasks
- **Accountability needed:** Want to trace failures to specific roles
- **Structured workflows:** Task has clear plan → execute → review flow
- **Domain expertise varies:** Different models/agents excel at different roles

Do NOT use when:
- **Simple single-step tasks:** Overhead not justified
- **Extremely tight latency:** Three-stage process adds delay
- **No clear planning phase:** Tasks are purely reactive
- **Cannot evaluate outputs:** Critic has no quality criteria

---

## Structure

### Architectural Diagram

```
                  ┌──────────────┐
                  │    User      │
                  │    Query     │
                  └──────┬───────┘
                         │
                         ↓
┌────────────────────────────────────────────┐
│              PLANNER AGENT                 │
│  - Analyzes query                          │
│  - Creates step-by-step plan               │
│  - Identifies required tools               │
│  - Estimates approach                      │
└─────────────┬──────────────────────────────┘
              │ Plan (structured steps)
              ↓
┌────────────────────────────────────────────┐
│             EXECUTOR AGENT                 │
│  - Receives plan                           │
│  - Executes each step sequentially         │
│  - Invokes tools as needed                 │
│  - Collects results                        │
│  - Handles errors                          │
└─────────────┬──────────────────────────────┘
              │ Output (execution results)
              ↓
┌────────────────────────────────────────────┐
│              CRITIC AGENT                  │
│  - Reviews output quality                  │
│  - Checks completeness                     │
│  - Validates correctness                   │
│  - Suggests improvements OR approves       │
└─────────────┬──────────────────────────────┘
              │
              ↓
        ┌─────┴─────┐
        │           │
    Approved    Needs Revision
        │           │
        ↓           └──→ [Back to Executor or Planner]
   Final Result
```

### Sequence Flow

```
User → Planner:
  Query: "Analyze last month's sales"

Planner → Executor:
  Plan:
    1. Query database for sales data
    2. Calculate total revenue
    3. Identify top products
    4. Generate summary report

Executor → Critic:
  Output:
    - Total Revenue: $150,000
    - Top Product: Widget A (35% of sales)
    - Report generated: sales_summary.pdf

Critic → User (if approved):
  ✓ Approved
  OR
Critic → Executor (if issues):
  ✗ Missing: comparison with previous month
  → Re-execute with additional step
```

---

## Participants

### 1. Planner Agent
**Responsibilities:**
- Analyze user query and requirements
- Decompose into logical subtasks
- Create step-by-step execution plan
- Identify required tools and resources
- Estimate complexity and approach

**Model Characteristics:**
- Can use smaller, faster model (cost optimization)
- Focused on strategic thinking
- Doesn't need tool execution capability

### 2. Executor Agent
**Responsibilities:**
- Receive and parse plan from Planner
- Execute each planned step in sequence
- Invoke tools and external APIs
- Handle errors and retries
- Collect and organize results
- Track progress through plan

**Model Characteristics:**
- May use domain-specific or specialized models
- Needs tool execution capabilities
- Handles implementation details

### 3. Critic Agent
**Responsibilities:**
- Review executor output for quality
- Check completeness against plan
- Validate correctness and accuracy
- Identify missing elements or errors
- Approve output OR provide feedback
- Suggest specific improvements

**Model Characteristics:**
- Can use specialized evaluation model
- Needs domain knowledge for quality assessment
- Focused on validation criteria

### 4. Orchestrator (optional)
**Responsibilities:**
- Coordinates communication between agents
- Manages handoffs and state
- Implements feedback loops
- Tracks accountability
- Handles failure cascades

---

## Collaborations

### Normal Flow (Success Path)

1. **User** submits query to **Orchestrator**
2. **Orchestrator** routes to **Planner**
3. **Planner** analyzes and creates plan
4. **Orchestrator** passes plan to **Executor**
5. **Executor** completes all steps, produces output
6. **Orchestrator** sends output to **Critic**
7. **Critic** reviews and approves
8. **Orchestrator** returns result to **User**

### Feedback Loop (Revision Path)

```
Planner → Executor → Critic
                       │
                       ↓ (Issues found)
                   Feedback
                       │
            ┌──────────┴──────────┐
            ↓                     ↓
        Executor              Planner
        (retry)            (revise plan)
```

### Accountability Chain

```
Failure Detection:
  ├─ Planner failed? → Bad decomposition, unrealistic plan
  ├─ Executor failed? → Tool errors, implementation bugs
  └─ Critic failed? → Missed quality issues, wrong criteria

Repair Strategies:
  ├─ Planner: Revise plan with better breakdown
  ├─ Executor: Retry with error handling
  └─ Critic: Adjust evaluation criteria
```

---

## Consequences

### Benefits

1. **Separation of Concerns:**
   - Each agent has clear, focused responsibility
   - Easier to debug and improve individual components
   - Can swap models per role for optimization

2. **Cost Optimization:**
   - Planner: Use smaller, faster model (GPT-3.5, Claude Haiku)
   - Executor: Use specialized/domain-specific models
   - Critic: Use quality-focused model
   - Research shows potential cost savings vs monolithic ReAct

3. **Better Accuracy:**
   - Explicit planning reduces hasty decisions
   - Critique catches errors before user sees them
   - Structured handoffs prevent information loss
   - Studies show 36+ point accuracy improvements with accountability

4. **Accountability & Debugging:**
   - Clear blame attribution: which agent failed?
   - Repair rate: how often does agent fix predecessor's errors?
   - Harm rate: how often does agent break working output?
   - Enables systematic improvement

5. **Faster Execution:**
   - Planner isn't re-invoked after each step
   - Executor runs steps in sequence without re-planning
   - Parallel execution possible for independent steps

6. **Quality Assurance:**
   - Built-in review before delivery
   - Catches completeness and correctness issues
   - Reduces user-facing errors

### Drawbacks

1. **Increased Complexity:**
   - Three agents instead of one
   - Orchestration logic required
   - More failure modes to handle

2. **Potential Latency:**
   - Three sequential stages
   - Though often faster than ReAct due to less LLM back-and-forth

3. **Handoff Challenges:**
   - Plan must be clear enough for Executor
   - Critic feedback must be actionable
   - Information can be lost between stages

4. **Rigidity:**
   - Less adaptive than ReAct during execution
   - Executor bound to plan even if better approach emerges
   - May need to restart from Planner

5. **Critique Quality:**
   - Critic can miss issues (false negatives)
   - Critic can reject good work (false positives)
   - Needs well-defined evaluation criteria

---

## Implementation

### Basic Python Implementation

```python
from typing import List, Dict, Optional
from dataclasses import dataclass
import anthropic

@dataclass
class Plan:
    """Represents a task plan."""
    steps: List[str]
    tools_needed: List[str]
    estimated_time: str

@dataclass
class ExecutionResult:
    """Result from executor."""
    outputs: List[str]
    success: bool
    errors: List[str]

@dataclass
class CriticReview:
    """Review from critic."""
    approved: bool
    feedback: str
    suggested_fixes: List[str]


class PlannerAgent:
    """Creates execution plans."""

    def __init__(self, api_key: str, model: str = "claude-haiku-4"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model  # Smaller/faster model

    def create_plan(self, query: str) -> Plan:
        """Generate step-by-step plan."""
        prompt = f"""Create a detailed step-by-step plan to accomplish this task:

{query}

Provide:
1. Numbered steps (be specific and actionable)
2. Tools/resources needed
3. Estimated complexity (simple/medium/complex)

Format:
STEPS:
1. [First step]
2. [Second step]
...

TOOLS: [list of tools]
COMPLEXITY: [simple/medium/complex]"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return self._parse_plan(response.content[0].text)

    def _parse_plan(self, response: str) -> Plan:
        """Parse LLM response into Plan object."""
        lines = response.strip().split('\n')
        steps = []
        tools = []
        complexity = "medium"

        current_section = None
        for line in lines:
            line = line.strip()
            if line.startswith("STEPS:"):
                current_section = "steps"
            elif line.startswith("TOOLS:"):
                current_section = "tools"
                tools_text = line.replace("TOOLS:", "").strip()
                if tools_text:
                    tools = [t.strip() for t in tools_text.split(',')]
            elif line.startswith("COMPLEXITY:"):
                complexity = line.replace("COMPLEXITY:", "").strip()
            elif current_section == "steps" and line:
                # Remove numbering
                step = line.lstrip('0123456789.-) ').strip()
                if step:
                    steps.append(step)

        return Plan(steps=steps, tools_needed=tools, estimated_time=complexity)


class ExecutorAgent:
    """Executes plan steps."""

    def __init__(self, api_key: str, tools: Dict, model: str = "claude-sonnet-4-5"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.tools = tools
        self.model = model

    def execute_plan(self, plan: Plan, query: str) -> ExecutionResult:
        """Execute all steps in the plan."""
        outputs = []
        errors = []

        for i, step in enumerate(plan.steps, 1):
            print(f"\nExecuting step {i}/{len(plan.steps)}: {step}")

            try:
                result = self._execute_step(step, query, outputs)
                outputs.append(result)
                print(f"✓ Complete: {result[:100]}...")
            except Exception as e:
                error_msg = f"Step {i} failed: {str(e)}"
                errors.append(error_msg)
                print(f"✗ {error_msg}")

        return ExecutionResult(
            outputs=outputs,
            success=len(errors) == 0,
            errors=errors
        )

    def _execute_step(self, step: str, original_query: str, prior_outputs: List[str]) -> str:
        """Execute a single step."""
        context = "\n".join([f"Previous output {i+1}: {out}" for i, out in enumerate(prior_outputs)])

        prompt = f"""Original task: {original_query}

Current step to execute: {step}

Context from previous steps:
{context if context else "None (this is the first step)"}

Execute this step and provide the result. If tools are needed, describe what you would do."""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


class CriticAgent:
    """Reviews execution quality."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-5"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def review(self, query: str, plan: Plan, result: ExecutionResult) -> CriticReview:
        """Review execution result."""
        prompt = f"""Review the following task completion:

ORIGINAL TASK:
{query}

PLAN:
{chr(10).join([f"{i+1}. {step}" for i, step in enumerate(plan.steps)])}

EXECUTION RESULTS:
{chr(10).join([f"Step {i+1}: {out}" for i, out in enumerate(result.outputs)])}

ERRORS:
{chr(10).join(result.errors) if result.errors else "None"}

Evaluate:
1. Completeness: Are all plan steps addressed?
2. Correctness: Do outputs match expected results?
3. Quality: Is the work well-done?

Respond with:
APPROVED: yes/no
FEEDBACK: [your assessment]
FIXES: [specific improvements needed, or "none"]"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return self._parse_review(response.content[0].text)

    def _parse_review(self, response: str) -> CriticReview:
        """Parse critic response."""
        approved = False
        feedback = ""
        fixes = []

        for line in response.strip().split('\n'):
            if line.startswith("APPROVED:"):
                approved = "yes" in line.lower()
            elif line.startswith("FEEDBACK:"):
                feedback = line.replace("FEEDBACK:", "").strip()
            elif line.startswith("FIXES:"):
                fixes_text = line.replace("FIXES:", "").strip()
                if fixes_text.lower() != "none":
                    fixes = [fixes_text]

        return CriticReview(
            approved=approved,
            feedback=feedback,
            suggested_fixes=fixes
        )


class PlannerExecutorCriticOrchestrator:
    """Orchestrates the PEC pattern."""

    def __init__(self, api_key: str):
        self.planner = PlannerAgent(api_key)
        self.executor = ExecutorAgent(api_key, tools={})
        self.critic = CriticAgent(api_key)

    def run(self, query: str, max_revisions: int = 2) -> Dict:
        """Execute PEC workflow."""
        print("="*60)
        print("PLANNING PHASE")
        print("="*60)
        plan = self.planner.create_plan(query)
        print(f"\nPlan created with {len(plan.steps)} steps:")
        for i, step in enumerate(plan.steps, 1):
            print(f"  {i}. {step}")

        for revision in range(max_revisions + 1):
            print(f"\n{'='*60}")
            print(f"EXECUTION PHASE (Attempt {revision + 1})")
            print("="*60)
            result = self.executor.execute_plan(plan, query)

            print(f"\n{'='*60}")
            print("CRITIQUE PHASE")
            print("="*60)
            review = self.critic.review(query, plan, result)
            print(f"\nApproved: {review.approved}")
            print(f"Feedback: {review.feedback}")

            if review.approved:
                print("\n✓ Task completed successfully!")
                return {
                    "success": True,
                    "plan": plan,
                    "result": result,
                    "review": review,
                    "revisions": revision
                }

            if revision < max_revisions:
                print(f"\n✗ Revisions needed. Attempt {revision + 2}/{max_revisions + 1}...")
                print(f"Fixes: {review.suggested_fixes}")
            else:
                print("\n✗ Max revisions reached.")
                return {
                    "success": False,
                    "plan": plan,
                    "result": result,
                    "review": review,
                    "revisions": revision + 1
                }

        return {"success": False}


# Usage
orchestrator = PlannerExecutorCriticOrchestrator(api_key="your-key")

result = orchestrator.run(
    "Create a report analyzing the top 5 best-selling products from last quarter"
)

if result["success"]:
    print("\n" + "="*60)
    print("FINAL OUTPUT")
    print("="*60)
    for i, output in enumerate(result["result"].outputs, 1):
        print(f"\nStep {i} output:\n{output}\n")
```

---

## Sample Code

### LangGraph Implementation

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator

class PECState(TypedDict):
    query: str
    plan: Annotated[list, operator.add]
    execution_results: Annotated[list, operator.add]
    critic_feedback: str
    approved: bool
    revision_count: int

def planner_node(state: PECState) -> PECState:
    """Planning phase."""
    planner = PlannerAgent(api_key="...")
    plan = planner.create_plan(state["query"])
    return {"plan": plan.steps}

def executor_node(state: PECState) -> PECState:
    """Execution phase."""
    executor = ExecutorAgent(api_key="...", tools={})
    plan_obj = Plan(steps=state["plan"], tools_needed=[], estimated_time="")
    result = executor.execute_plan(plan_obj, state["query"])
    return {"execution_results": result.outputs}

def critic_node(state: PECState) -> PECState:
    """Critique phase."""
    critic = CriticAgent(api_key="...")
    plan_obj = Plan(steps=state["plan"], tools_needed=[], estimated_time="")
    result_obj = ExecutionResult(outputs=state["execution_results"], success=True, errors=[])
    review = critic.review(state["query"], plan_obj, result_obj)

    return {
        "approved": review.approved,
        "critic_feedback": review.feedback,
        "revision_count": state.get("revision_count", 0) + 1
    }

def should_revise(state: PECState) -> str:
    """Decide whether to revise or finish."""
    if state["approved"]:
        return "end"
    if state.get("revision_count", 0) >= 2:
        return "end"
    return "revise"

# Build graph
workflow = StateGraph(PECState)
workflow.add_node("planner", planner_node)
workflow.add_node("executor", executor_node)
workflow.add_node("critic", critic_node)

workflow.set_entry_point("planner")
workflow.add_edge("planner", "executor")
workflow.add_edge("executor", "critic")
workflow.add_conditional_edges(
    "critic",
    should_revise,
    {"revise": "executor", "end": END}
)

app = workflow.compile()
```

---

## Known Uses

### Academic Research
- **LangChain Blog (2024):** "Planning Agents" - Introduced Plan-and-Execute pattern
- **Research on Accountability:** Studies showing 36+ point accuracy improvements with structured handoffs

### Industry Applications

1. **Software Development:**
   - Code generation with planning, implementation, review
   - GitHub Copilot workspace (conceptually similar)

2. **Business Process Automation:**
   - Report generation: plan sections, write content, review quality
   - Data analysis: plan analysis, run queries, validate results

3. **Content Creation:**
   - Technical writing: outline, draft, edit
   - Documentation: plan structure, write sections, review

4. **Research Workflows:**
   - Literature review: plan search strategy, gather papers, synthesize

### Frameworks
- **LangChain/LangGraph:** Built-in Plan-and-Execute agent type
- **CrewAI:** Role-based agents (planner, executor, reviewer roles)
- **AutoGen:** Multi-agent conversations with specialized roles

---

## Related Patterns

### Composed Of
- **Chain-of-Thought:** Planner uses CoT for plan generation
- **ReAct:** Executor may use ReAct for individual steps

### Alternatives
- **ReAct:** Single agent doing both planning and execution
- **Clarifier-Loop:** Simpler two-role pattern (writer + critic)

### Extends
- **Multi-Agent Collaboration:** PEC is specific instance with 3 roles

### Variants
- **Planner-Executor:** Without critic (two-role)
- **Planner-Multiple-Executors:** Parallel execution
- **Hierarchical PEC:** Nested PEC for complex tasks

---

## References

1. LangChain. (2024). *Planning Agents.* https://blog.langchain.com/planning-agents/

2. LangChain. *Plan-and-Execute.* https://langchain-ai.github.io/langgraph/tutorials/plan-and-execute/plan-and-execute/

3. DeepLearning.AI. *Agentic Design Patterns Part 4: Planning.* https://www.deeplearning.ai/the-batch/agentic-design-patterns-part-4-planning/

4. Research on Multi-Agent LLM Pipelines. *Traceability and Accountability in Role-Specialized Multi-Agent LLM Pipelines.* arXiv:2510.07614

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
