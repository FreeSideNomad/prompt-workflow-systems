"""
Extracted from: LangGraph Implementation
Original length: 343 lines
Language: python

This is the complete implementation referenced in the guide.
"""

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
```text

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

### 4.2.2 Sequential Workflow

# Sequential Workflow Pattern

## Pattern Name and Classification

**Name:** Sequential Workflow (Pipeline)
**Classification:** Multi-Step Orchestration Pattern
**Category:** Behavioral Pattern

---

## Intent

Structure complex tasks as a linear sequence of specialized processing steps, where each step transforms the output of the previous step, creating a predictable and maintainable workflow pipeline.

---

## Also Known As

- Pipeline Pattern
- Chain Pattern (not to be confused with CoT)
- Linear Workflow
- Step-by-Step Processing

---

## Motivation

### Problem

Complex tasks often require multiple distinct processing phases:
1. Data gathering
2. Analysis
3. Transformation
4. Validation
5. Formatting

Handling all steps in a single monolithic prompt leads to:
- Reduced reliability (too many responsibilities)
- Difficult debugging (can't isolate failures)
- Poor reusability (can't reuse individual steps)
- Limited modularity (can't swap implementations)

### Solution

```text
Input → Step 1 → Step 2 → Step 3 → Step 4 → Output
        (Gather)  (Analyze) (Transform) (Format)

Each step:
- Receives output from previous step
- Performs single responsibility
- Passes result to next step
```text

---

## Structure

### Components

**Pipeline:**
- Orchestrates step execution
- Manages state flow between steps
- Handles errors and retries

**Steps:**
- Specialized processing units
- Stateless transformations
- Independent and reusable

**State:**
- Accumulates outputs from each step
- Provides context to downstream steps

---

## Implementation

**Design approach:** This implementation creates a linear pipeline where each step is a self-contained transformation that receives accumulated context from all previous steps. The workflow orchestrator executes steps in sequence, maintaining an accumulating context dictionary that grows with each step's output. This enables later steps to reference any earlier output while keeping individual steps simple and focused on single responsibilities.

**Key components:**
- `WorkflowStep` class: Encapsulates a single transformation with name, prompt template, and execution logic
- `SequentialWorkflow` class: Orchestrator that manages step collection and sequential execution
- Context dictionary: Accumulates outputs keyed by step name, enabling flexible cross-step references
- `add_step()`: Fluent interface for building pipelines declaratively
- `execute()`: Main loop that runs steps in order, updating context after each step

```python
from typing import List, Dict, Any, Callable
import anthropic

class WorkflowStep:
    """Single step in sequential workflow."""

    def __init__(self, name: str, prompt_template: str, client: anthropic.Anthropic):
        self.name = name
        self.prompt_template = prompt_template
        self.client = client

    def execute(self, context: Dict[str, Any]) -> str:
        """Execute step with context from previous steps."""
        prompt = self.prompt_template.format(**context)

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


class SequentialWorkflow:
    """Linear pipeline of processing steps."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.steps: List[WorkflowStep] = []

    def add_step(self, name: str, prompt_template: str):
        """Add step to pipeline."""
        step = WorkflowStep(name, prompt_template, self.client)
        self.steps.append(step)
        return self

    def execute(self, initial_input: str) -> Dict[str, Any]:
        """Run all steps sequentially."""
        context = {"input": initial_input}

        for step in self.steps:
            print(f"Executing: {step.name}")
            result = step.execute(context)
            context[step.name] = result
            context["previous_output"] = result

        return context


# Usage: Research Report Pipeline
workflow = SequentialWorkflow(api_key="your-key")

workflow.add_step(
    "gather",
    "Research topic: {input}\n\nGather 3-5 key facts:"
).add_step(
    "analyze",
    "Facts: {gather}\n\nAnalyze trends and patterns:"
).add_step(
    "synthesize",
    "Analysis: {analyze}\n\nWrite executive summary:"
).add_step(
    "format",
    "Summary: {synthesize}\n\nFormat as markdown report:"
)

result = workflow.execute("AI agents in 2025")
print(result["format"])  # Final formatted report