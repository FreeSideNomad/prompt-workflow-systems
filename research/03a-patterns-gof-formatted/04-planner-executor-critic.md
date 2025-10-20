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
# Simplified for illustration
# Full implementation: code/examples/04-planner-executor-critic/basic_pec.py

import json
from typing import Dict, Any

class PlannerExecutorCritic:
    """Implementation of the PEC pattern with three specialized roles."""

    def __init__(self):
        self.client = create_client()

    def plan(self, goal: str) -> str:
        """Create a step-by-step plan to achieve the goal."""
        system_prompt = """You are an expert planner. Given a goal,
create a clear, step-by-step plan to achieve it.
Format your plan as numbered steps. Be specific and actionable."""

        prompt = f"Goal: {goal}\n\nCreate a detailed plan:"
        plan = self.client.complete(prompt=prompt,
                                    system=system_prompt,
                                    temperature=0.3)
        return plan

    def execute(self, goal: str, plan: str) -> str:
        """Execute the plan to produce the final output."""
        system_prompt = """You are an expert executor. Given a goal
and a plan, produce the final output following the plan carefully.
Focus on quality and completeness."""

        prompt = f"""Goal: {goal}

Plan:
{plan}

Now execute this plan and provide the final output:"""

        output = self.client.complete(prompt=prompt,
                                      system=system_prompt,
                                      temperature=0.5)
        return output

    def critique(self, goal: str, output: str) -> Dict[str, Any]:
        """Evaluate the output and suggest improvements."""
        system_prompt = """You are an expert critic. Evaluate outputs
against goals and provide constructive feedback.

Respond in JSON format:
{
  "score": <1-10>,
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "suggestions": ["suggestion1", "suggestion2"]
}"""

        prompt = f"""Goal: {goal}

Output to evaluate:
{output}

Provide your evaluation in JSON format:"""

        critique_text = self.client.complete(prompt=prompt,
                                             system=system_prompt,
                                             temperature=0.0)
        try:
            # Parse JSON from response
            start = critique_text.find("{")
            end = critique_text.rfind("}") + 1
            json_str = critique_text[start:end]
            return json.loads(json_str)
        except Exception:
            return {"score": 5, "suggestions": [critique_text]}

    def run(self, goal: str, max_iterations: int = 3,
            target_score: int = 8) -> str:
        """Run the full PEC workflow with refinement loop."""
        # Planning phase
        plan = self.plan(goal)

        # Execution phase
        output = self.execute(goal, plan)

        # Critique and refine loop
        for i in range(max_iterations):
            critique = self.critique(goal, output)
            score = critique.get("score", 0)

            if score >= target_score:
                break

            # Refine based on feedback
            output = self.refine(goal, output, critique)

        return output
```

---

## Sample Code

### LangGraph Implementation

```python
# Simplified for illustration
# Full implementation: code/examples/04-planner-executor-critic/basic_pec.py

from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator
class PECState(TypedDict):
def planner_node(state: PECState) -> PECState:
def executor_node(state: PECState) -> PECState:
    executor = ExecutorAgent(api_key="...", tools={})
    plan_obj = Plan(steps=state["plan"], tools_needed=[], estimated_time="")
    result = executor.execute_plan(plan_obj, state["query"])
    return {"execution_results": result.outputs}
def critic_node(state: PECState) -> PECState:
def should_revise(state: PECState) -> str:
```

---

## Implementation Variations

The Planner-Executor-Critic pattern manifests in multiple forms across production systems. Understanding these variations helps you select the architecture that best fits your requirements for cost, complexity, and capability.

### Role Separation Strategies

The most fundamental variation is how strictly you separate the three roles. In the **pure separation model**, three distinct LLM instances (potentially different models) handle planning, execution, and critique. The planner might use a smaller, faster model like Claude Haiku focused on strategic decomposition. The executor uses a larger model like Claude Sonnet with tool-calling capabilities. The critic uses a specialized model optimized for evaluation and verification. This separation enables cost optimization—using expensive models only where their capabilities are essential—and allows role-specific prompt engineering. However, it increases orchestration complexity and communication overhead between agents.

The **shared model with role prompting** variation uses a single LLM with different system prompts for each role. The same Claude Sonnet instance becomes the planner when prompted with "You are a strategic planning agent," the executor when prompted with "You are an execution agent with these tools," and the critic when prompted with "You are a quality assurance reviewer." This simplifies infrastructure and reduces the number of API connections, but sacrifices the cost benefits of model specialization. It works well when you prioritize simplicity over optimization or when your volume doesn't justify multi-model complexity.

The **hybrid approach** uses a large model for planning and critique (roles requiring judgment and strategic thinking) but smaller, specialized models or even rule-based systems for execution. If execution steps are well-defined tool calls—running database queries, calling APIs, performing calculations—you might use lightweight executors that don't require LLM sophistication. One production system used GPT-4 for planning and critique but executed 80% of plan steps with deterministic code, calling the LLM executor only for ambiguous steps. This achieved significant cost savings while maintaining quality.

### Iteration Limits and Feedback Loops

How many times the system iterates between roles dramatically affects behavior and cost. The **single-pass model** executes plan → execute → critique once, delivering results even if the critic identifies issues. This provides fast, predictable execution but may deliver suboptimal results. Use this when latency is critical and users can tolerate imperfection, or when critique serves primarily as quality metrics for monitoring rather than enforcement.

The **bounded iteration model** allows a fixed number of revision cycles (typically 2-3). If the critic rejects the output, the system returns to either the executor (for implementation fixes) or the planner (for strategy revision), attempting up to N times before terminating. This balances quality improvement against runaway costs. Production systems often set iteration limits based on task priority—high-value tasks get more iterations, routine tasks get one.

The **quality threshold model** iterates until the critic's evaluation score exceeds a threshold or a maximum iteration count is reached. The critic rates outputs on a scale (e.g., 1-10), and the system continues revising until achieving a target score (e.g., 8+) or exhausting retries. This directly ties computational investment to quality achievement but requires a reliable scoring function. One customer support system used this approach, targeting a "completeness score" of 9/10, which reduced customer follow-up questions by 35% but increased average response time by 40%.

The **adaptive iteration model** adjusts iteration count based on task characteristics. Simple tasks get one iteration; complex tasks flagged by the planner as "high difficulty" get more. This requires the planner to estimate task complexity, but it optimizes resource allocation—spending more where it matters. Implementation typically involves the planner including a complexity/confidence score in its output, which the orchestrator uses to set iteration limits.

### Critic Feedback Granularity

The critic's feedback can range from binary approval to detailed improvement suggestions. **Binary critique** simply approves or rejects, forcing the executor to guess what to fix. This is fast but often leads to repeated failures on the same issues. **Categorical feedback** identifies which aspects failed—"completeness," "correctness," "clarity"—giving the executor direction without prescribing fixes. **Detailed prescriptive feedback** specifies exactly what to change: "Add error handling for API timeout" or "Include comparison with previous month's data." This maximizes repair success rate but requires more sophisticated critique prompts and increases critique latency.

Production systems often use tiered feedback: the critic first performs quick binary checks (does the output address all plan steps?), then provides detailed feedback only if initial checks pass but quality is insufficient. This speeds common-case processing while providing detailed guidance when needed.

### Planner Output Format

The plan's structure affects how easily the executor can follow it and how effectively the critic can verify completion. **Natural language plans** describe steps in prose: "First, query the database for sales data. Then, calculate metrics. Finally, generate the report." This is flexible and easy to generate but can be ambiguous. The executor might interpret steps differently than the planner intended.

**Structured plans** use schemas like JSON or YAML with explicit fields: step number, action type, required inputs, expected outputs, dependencies. This eliminates ambiguity and enables programmatic verification but requires more sophisticated plan generation and parsing. One system's planner generated plans as JSON arrays with fields: `{"step": 1, "action": "database_query", "sql": "SELECT...", "expected_output": "DataFrame with columns X, Y, Z"}`. The executor and critic could programmatically verify each step against this specification.

**Hybrid plans** combine structure with flexibility: structured metadata (step IDs, dependencies) with natural language descriptions. This balances machine parsability with human readability and LLM flexibility. LangGraph's Plan-and-Execute implementation uses this approach, representing plans as lists of step objects with both structured fields and natural language descriptions.

### When to Use Each Variation

Choose pure role separation with different models when cost optimization is critical and you have the infrastructure to manage multi-model systems. Use shared model with role prompting when simplicity and fast implementation matter more than cost. Implement bounded iteration (2-3 cycles) as a default for most production systems—it catches most errors without runaway costs. Use quality threshold iteration for critical tasks where quality justifies variable cost. Reserve single-pass execution for latency-critical applications. Start with categorical feedback (simpler to implement) and upgrade to detailed prescriptive feedback if repair rates are insufficient. Use structured plans when plan steps map to well-defined tools, and natural language plans when execution requires flexible interpretation.

---

## Known Uses

The Planner-Executor-Critic pattern has evolved from a theoretical architecture into a widely deployed pattern across diverse production systems. Real-world implementations reveal both the pattern's versatility and the practical adaptations required for production deployment.

### Academic Research Foundations

The Plan-and-Execute architecture gained formal attention through LangChain's 2024 blog post "Planning Agents," which introduced three related implementations: the basic Plan-and-Execute agent, LLMCompiler (which optimizes parallel execution of independent plan steps), and ReWOO (which minimizes LLM calls by planning the entire workflow upfront). These frameworks demonstrated that separating planning from execution could reduce latency and cost compared to ReAct-style agents that invoke the LLM after every action.

More recent research on accountability in multi-agent systems provides rigorous evidence for PEC's benefits. A 2024 study on "Traceability and Accountability in Role-Specialized Multi-Agent LLM Pipelines" introduced critical metrics: **repair rate** (how often an agent corrects errors from predecessors) and **harm rate** (how often an agent introduces errors into previously correct work). The research found that structured handoffs between specialized roles raised accuracy by more than 36 points compared to monolithic agents. Crucially, the study showed that role specialization is real—executors repaired upstream errors at a 10% rate while critics repaired at a 5% rate, indicating distinct capabilities emerge from role-specific prompting and tool access.

This research formalized what production engineers observed empirically: separating concerns into plan-execute-critique creates natural checkpoints where errors can be caught and corrected, preventing failure cascades where one mistake compounds into system-wide breakdown.

### Enterprise Production Systems

**Microsoft AutoGen** has been deployed by numerous enterprises for complex multi-step workflows. AutoGen's group chat functionality enables PEC-style architectures where a planner agent decomposes tasks, multiple executor agents handle specialized subtasks, and a critic agent reviews outputs before delivery. Companies like LinkedIn and Uber have used AutoGen (and its evolution into Magentic-One) for internal tooling. While specific metrics are proprietary, public discussions indicate that AutoGen's multi-agent patterns reduce debugging time by making failures traceable to specific agents—when something breaks, logs clearly show which agent's output caused the issue.

**Salesforce Agentforce**, deployed by companies like OpenTable and Fisher & Paykel, implements a variant of PEC for customer service automation. The system plans a resolution strategy, executes steps (looking up account information, checking policies, drafting responses), and validates responses before sending them to customers. Fisher & Paykel reported that Agentforce handles 60+ customer inquiries autonomously with quality comparable to human agents. The built-in critique phase catches incomplete or incorrect responses that would otherwise require human intervention, reducing escalation rates.

**LangGraph Production Deployments** across hundreds of companies (including Klarna, Discord, and several unnamed Fortune 500s) often implement PEC patterns. LangGraph's state-based architecture makes PEC natural to implement: the planner node outputs a plan in graph state, executor nodes process steps sequentially or in parallel, and a critic node reviews outputs before the graph terminates. Klarna's AI assistant, which handles customer service for millions of users, uses a planning phase to determine what information to retrieve and actions to take, execution to perform those actions, and validation before responding. Public reports indicate the system handles two-thirds of customer service inquiries autonomously, with satisfaction scores matching human agents.

### Software Development Tooling

**GitHub Copilot Workspace** (in preview as of early 2025) conceptually implements PEC for software tasks. When you describe a feature or bug fix, Copilot generates a plan (files to modify, functions to add, tests to write), shows this plan to you (human critic), executes the approved plan, and generates a pull request. The human-in-the-loop critique step is crucial—Copilot's plan might be wrong, and catching mistakes before execution prevents wasted work. Early users report that the planning phase helps them understand the scope of changes before committing, reducing surprise scope creep.

**Cursor's AI agent features** use planning for complex refactoring and architectural changes. When you ask Cursor to restructure code or implement a multi-file feature, it generates a plan of changes, executes them across files, and validates that tests still pass (automated critique). The structured approach handles complexity that single-shot code generation struggles with—Cursor knows the order of operations and can verify consistency across files.

**DoorDash Delivery Support Agent** for "Dashers" (delivery drivers) implements PEC for troubleshooting. When a driver reports an issue, the system first condenses the conversation to extract the core problem (planning phase), searches for similar resolved cases and executes resolution steps (execution phase), and validates that the proposed solution addresses the specific issue before delivering it (critique phase). DoorDash reported significant reductions in average resolution time while maintaining high quality through the critique gate.

### Business Process Automation

**Document generation systems** across legal, consulting, and financial services firms widely adopt PEC patterns. A contract generation system might plan document structure (sections, clauses, terms to include), execute by generating each section, and critique for completeness, consistency, and compliance before delivering to attorneys. One legal tech company reported that their PEC-based contract drafting system reduced attorney review time by 50% because the built-in critique caught common errors (missing clauses, inconsistent terminology, wrong jurisdiction) that previously required attorney correction.

**Data analysis pipelines** increasingly use PEC to generate business intelligence reports. The planner determines what analyses to run, what visualizations to create, and how to structure the report. The executor runs SQL queries, generates charts, and drafts narrative summaries. The critic validates that all requested metrics are present, visualizations are appropriate for the data, and narratives accurately reflect the numbers. One analytics platform reported 40% reduction in report revisions after adding a critique phase—errors caught before users saw them.

**CrewAI implementations** across startups and enterprises explicitly use role-based agents matching the PEC pattern. CrewAI's declarative approach makes defining planner, executor, and reviewer roles straightforward. Use cases span content creation (plan article structure, write sections, review quality), market research (plan research questions, gather data, synthesize findings), and customer communication (plan response strategy, draft message, review tone and completeness). Adoption is growing particularly in startups where CrewAI's simplicity enables fast implementation without deep agent framework expertise.

### Key Patterns Across Known Uses

Real-world PEC deployments share common adaptations. Most implement bounded iteration (2-3 cycles maximum) rather than unlimited refinement—balancing quality with cost predictability. Most use quality metrics from the critic for monitoring and continuous improvement even when they deliver imperfect results—treating critique as telemetry, not just a gate. Most implement logging and traceability at role boundaries—when something fails, they need to know whether planning, execution, or critique was at fault. Finally, most started with simpler patterns (ReAct or single-agent) and migrated to PEC after encountering quality or debugging issues—PEC is typically an evolution, not a starting point.

The absence of PEC in certain domains is also informative. Simple chatbots, FAQ systems, and content recommendation engines rarely use PEC—the overhead isn't justified for straightforward tasks. Real-time applications with sub-second latency requirements typically can't afford PEC's multi-stage processing. The pattern excels in complex, multi-step, quality-critical tasks where the cost of mistakes exceeds the cost of careful processing.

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
