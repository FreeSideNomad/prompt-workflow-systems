"""
Extracted from: LangGraph Implementation
Original length: 520 lines
Language: python

This is the complete implementation referenced in the guide.
"""

from langgraph.graph import StateGraph, Send
from typing import TypedDict, List

class OrchestratorState(TypedDict):
    task: str
    subtasks: List[dict]
    results: List[str]
    final_output: str

def orchestrator_node(state: OrchestratorState):
    """Decompose and delegate."""
    # Create subtasks
    subtasks = decompose_task(state['task'])

    # Use Send API to create dynamic workers
    return [Send("worker", {"subtask": st}) for st in subtasks]

def worker_node(state: dict):
    """Execute subtask."""
    return {"result": execute_subtask(state['subtask'])}

def synthesizer_node(state: OrchestratorState):
    """Combine results."""
    return {"final_output": synthesize(state['results'])}

# Build graph
workflow = StateGraph(OrchestratorState)
workflow.add_node("orchestrator", orchestrator_node)
workflow.add_node("worker", worker_node)
workflow.add_node("synthesizer", synthesizer_node)

workflow.set_entry_point("orchestrator")
# orchestrator sends to workers dynamically
workflow.add_edge("worker", "synthesizer")
workflow.add_edge("synthesizer", END)

app = workflow.compile()
```text

---

## Implementation Variations

The Orchestrator-Worker pattern can be implemented in several ways, each suited to different requirements and constraints. Understanding these variations helps you choose the right approach for your specific use case.

### Static Worker Pool

In this variation, workers are pre-registered with fixed specializations. The orchestrator maintains a registry of available workers and routes subtasks based on keyword matching or simple heuristics. This approach works well when task types are predictable and the number of specializations is limited. For example, a technical writing system might always need research, analysis, and writing workers.

The main advantage is simplicity and predictability. Workers can be initialized once with specialized prompts and tools, reducing orchestration overhead. However, this approach lacks flexibility. If a task requires a specialization not in the pool, the system must fall back to a general-purpose worker or fail gracefully. Static pools work best for well-defined domains where task types rarely change.

### Dynamic Worker Creation

More sophisticated implementations create workers on-demand based on task analysis. The orchestrator examines the input task, determines required specializations, and spawns workers with custom prompts tailored to specific subtasks. This is particularly powerful for open-ended tasks where requirements emerge during decomposition.

LangGraph's Send API exemplifies this approach, allowing the orchestrator to dynamically create worker nodes during graph execution. The framework in AutoGen and CrewAI supports spawning agents with role-specific configurations. Dynamic creation provides maximum flexibility but introduces complexity in worker lifecycle management and potential performance overhead from repeated initialization.

### Hierarchical Orchestration

For extremely complex workflows, orchestration itself can be hierarchical. A top-level orchestrator delegates to mid-level orchestrators, which in turn manage specialized workers. This pattern mirrors organizational structures in large companies where executives delegate to managers who supervise individual contributors.

Hierarchical orchestration shines when tasks have natural decomposition levels. For instance, a product launch task might decompose into marketing, engineering, and sales subtasks, each requiring its own set of specialized workers. The trade-off is increased coordination complexity and the risk of communication overhead between orchestration layers. Use this variation only when task complexity genuinely requires multiple coordination levels.

### Hybrid Coordination Models

Modern systems often blend orchestration with peer-to-peer communication. While a central orchestrator handles task decomposition and result synthesis, workers can communicate directly for subtask dependencies or information sharing. This reduces bottlenecks where workers would otherwise wait for the orchestrator to relay messages.

The AutoGen framework supports this through its group chat mechanism, where the manager agent orchestrates high-level flow while agents can engage in direct dialogue. The challenge lies in maintaining coherence when both centralized and decentralized communication occur simultaneously. Careful protocol design ensures workers know when to coordinate directly versus routing through the orchestrator.

---

## Consequences

### Benefits
- **Specialization:** Workers excel at specific tasks
- **Parallelization:** Independent workers run concurrently
- **Scalability:** Add workers as needed
- **Modularity:** Replace/upgrade workers independently

### Drawbacks
- **Coordination overhead:** Orchestrator complexity
- **Communication costs:** Multiple LLM calls
- **Synthesis challenges:** Combining diverse outputs

---

## Trade-off Analysis

Understanding the performance, cost, and maintenance implications of the Orchestrator-Worker pattern is crucial for making informed architectural decisions. This pattern involves trade-offs that may make it unsuitable for certain applications despite its power.

### Performance Implications

The orchestrator-worker pattern introduces latency through multiple sequential phases: task decomposition, worker assignment, parallel execution, and result synthesis. Each phase requires at least one LLM call, with workers executing in parallel. For a task with three workers, you face a minimum of three serial LLM calls (decompose, execute, synthesize) plus the parallel worker execution time.

However, this overhead often pays dividends in quality. Research shows that specialized agents in orchestrated systems can outperform single-agent approaches by 90% on complex tasks requiring diverse expertise. The key is ensuring that task complexity justifies the coordination cost. For simple queries answerable in a single turn, orchestration is overkill.

Throughput considerations matter too. While individual tasks may take longer, an orchestrator can manage many tasks concurrently by maintaining separate worker pools or reusing workers across requests. This makes the pattern attractive for high-volume scenarios where amortizing orchestration costs across many tasks improves overall system efficiency.

### Cost Considerations

The economic impact centers on API call volume. A typical orchestrator-worker flow makes N+2 LLM calls where N is the number of workers: one for decomposition, N for worker execution, and one for synthesis. If decomposition creates four subtasks, you incur six API calls versus one for a monolithic approach.

Smart cost optimization involves using tiered models. Use smaller, cheaper models (Claude Haiku or GPT-3.5) for routine workers and reserve premium models (Claude Opus or GPT-4) for complex synthesis or critical workers. Research on agentic plan caching shows that caching decomposition results can reduce serving costs by 46% when similar tasks repeat.

Token consumption is another factor. Synthesis prompts include all worker outputs, potentially creating large contexts. If three workers each produce 500-token responses, the synthesis prompt starts with 1500 tokens of context before any new generation. Monitor cumulative token usage across all phases to avoid cost surprises.

### Maintenance Burden

Orchestrator-worker systems are inherently more complex than single-agent systems. You must maintain prompts for decomposition, worker selection logic, synthesis strategies, and individual worker specializations. Each component becomes a potential failure point requiring monitoring and debugging.

Debugging distributed agent failures presents unique challenges. When output quality degrades, is the problem in task decomposition, a specific worker, worker selection logic, or synthesis? Comprehensive logging becomes essential, tracking inputs and outputs at each phase. The worker_outputs dictionary in the implementation serves this purpose, preserving the full execution trace.

Evolution and experimentation also grow more complex. Improving a worker's performance might require retuning the orchestrator's selection logic or synthesis approach. Changes cascade through the system in ways that make A/B testing more involved than with monolithic agents. Plan for infrastructure to support versioning and parallel experimentation.

### When NOT to Use This Pattern

The Orchestrator-Worker pattern is powerful but not universally applicable. Avoid it when tasks are simple enough for single-agent handling. The coordination overhead cannot be justified for straightforward queries like factual lookups or simple transformations.

Low-latency requirements also discourage this pattern. If response time matters more than quality, the multiple serial orchestration phases introduce unacceptable delays. Consider prompt chaining or sequential workflows for time-sensitive applications.

Budget constraints matter too. If you are operating under strict API cost limits, the N+2 call structure may exceed your budget. Single-agent approaches with careful prompt engineering can deliver adequate results at fraction of the cost.

Finally, avoid orchestration when task decomposition is unstable or unpredictable. If your orchestrator cannot reliably break tasks into coherent subtasks, workers receive poorly specified work and synthesis becomes impossible. The pattern assumes that decomposition is a solvable problem for your domain.

---

## Known Uses

The Orchestrator-Worker pattern has seen widespread adoption across AI agent frameworks and production systems. These real-world examples demonstrate how organizations apply the pattern to solve complex problems.

### Framework Implementations

LangGraph provides native support through its Send API, which enables dynamic worker creation during graph execution. The hierarchical teams pattern allows agents themselves to be LangGraph objects, creating recursive orchestration where subagents form specialized teams. This flexibility has made LangGraph popular for building sophisticated multi-agent systems.

Microsoft's AutoGen framework implements the pattern through its group chat with manager agent architecture. The manager orchestrates conversation flow among specialized agents, deciding which agent should speak next based on the current context. AutoGen's strength lies in enabling both orchestrated and peer-to-peer agent communication within the same system.

CrewAI takes a role-based approach where crews organize agents with defined responsibilities. The framework supports both sequential and parallel task execution under a central crew controller. CrewAI's structured task hand-offs make it particularly suitable for business process automation where clearly defined roles mirror organizational structures.

Amazon Web Services released its Multi-Agent Orchestrator in late 2024, providing cloud-native infrastructure for orchestrated agent systems. AWS Bedrock achieved general availability for multi-agent collaboration in March 2025, bringing enterprise-grade orchestration to production environments with built-in monitoring and cost management.

### Production Applications

Claude's subagent system demonstrates the pattern at scale. A lead Claude Opus 4 agent coordinates multiple Claude Sonnet 4 subagents working in parallel, with benchmarks showing 90.2% performance improvements on complex research tasks. For queries like identifying all board members of S&P 500 IT companies, the orchestrator decomposes the research across multiple specialized subagents that execute concurrently.

Cybersecurity platforms employ orchestrator-worker architectures for threat detection and response. One agent queries log data from network nodes, another interprets compliance frameworks like GDPR or HIPAA to assess regulatory severity, a third simulates mitigation strategies, and the orchestrator evaluates collective outputs to recommend actions to human analysts. This distributed analysis provides comprehensive threat assessment beyond any single agent's capability.

Uber's systems utilize orchestration for ride-sharing optimization. Different AI agents handle driver-rider matching, dynamic pricing, and demand prediction. The orchestration layer ensures that demand predictions inform matching algorithms, positioning drivers in high-demand areas while pricing adjusts dynamically based on real-time forecasts and availability. This coordination across specialized agents enables the complex optimization required for efficient ride-sharing at global scale.

Technical analysis platforms have built stock analysis systems where orchestrators fetch data once, distribute it to workers computing different indicators like RSI, MACD, Bollinger Bands, and moving averages, wait for results, build a comprehensive summary, and generate markdown reports. This demonstrates the pattern's applicability to financial analysis requiring multiple analytical perspectives.

### Research and Content Generation

Content generation pipelines increasingly employ orchestrator-worker architectures. Specialized agents handle research, outlining, drafting, citation formatting, and fact-checking under central coordination. The orchestrator manages role dependencies and integrates outputs into coherent documents. This mirrors human writing teams where researchers, writers, and editors collaborate.

Customer service systems combine ChatGPT agents for natural language interaction with SQL agents for database queries under orchestrator control. The orchestrator routes user questions to appropriate specialists and synthesizes responses that blend conversational context with retrieved data. One startup reported that this architecture enabled their AI to handle both customer dialogue and internal database operations within single support sessions.

Academic research platforms use orchestrated agents for literature review automation. Workers retrieve papers from different databases, extract methodologies, synthesize findings across sources, and identify research gaps. The orchestrator ensures comprehensive coverage and produces structured literature reviews that would require weeks of manual research.

---

## Related Patterns

The Orchestrator-Worker pattern relates to and composes with other agent patterns in meaningful ways. Understanding these relationships helps you design comprehensive systems that leverage multiple patterns appropriately.

### Composition with Other Patterns

Orchestrator-Worker combines naturally with the Planner-Executor-Critic pattern. The orchestrator can function as the planner, decomposing tasks and creating execution plans for workers. Workers then act as executors carrying out planned subtasks. A critic agent can evaluate worker outputs before synthesis, creating a feedback loop that improves result quality. This composition provides both task decomposition and quality assurance.

The pattern also layers well with Prompt Chaining. Individual workers can internally use prompt chains for multi-step subtask execution while the orchestrator manages higher-level workflow. This creates a two-tier architecture where orchestration handles coarse-grained task decomposition and chaining manages fine-grained processing within workers.

Routing patterns can enhance worker selection. Rather than simple keyword matching, use a Router agent to analyze subtasks and intelligently assign them to workers based on semantic similarity or learned routing logic. This improves worker utilization and reduces misrouted subtasks that degrade output quality.

### Alternative Patterns

Sequential Workflow represents the primary alternative for multi-step processing. Where Orchestrator-Worker creates a hub-and-spoke topology with parallel worker execution, Sequential Workflow chains steps linearly. Choose sequential patterns when subtasks have strict dependencies and must execute in order. Choose orchestration when subtasks are independent and benefit from parallel execution.

MapReduce for Agents offers another alternative for embarrassingly parallel problems. If your task involves applying the same operation to many independent inputs, MapReduce provides simpler coordination than full orchestration. However, MapReduce assumes homogeneous workers while Orchestrator-Worker supports specialized heterogeneous agents.

Blackboard architectures provide decentralized coordination where agents independently read from and write to shared memory. This contrasts with Orchestrator-Worker's centralized control. Blackboard patterns suit problems where coordination emerges from shared state rather than explicit delegation, like collaborative problem-solving where agents contribute insights asynchronously.

### Evolution Path

Teams often evolve toward Orchestrator-Worker as systems grow complex. The progression typically starts with a single agent handling all tasks. As limitations emerge, teams add Prompt Chaining to break work into sequential steps. When parallel processing becomes necessary, Sequential Workflow gives way to Orchestrator-Worker for independent subtasks.

Further evolution may introduce hierarchical orchestration as task complexity increases. What began as a simple orchestrator with three workers might grow into a two-tier system where domain-specific orchestrators manage worker teams. This mirrors organizational scaling where flat structures become hierarchical as teams grow.

The key is evolving intentionally based on measured need rather than premature optimization. Start simple with single agents or prompt chains. Introduce orchestration when profiling reveals parallel execution opportunities or when task complexity overwhelms monolithic approaches. Add hierarchy only when a single orchestration layer cannot effectively manage worker coordination.

---

## Design Considerations

Implementing the Orchestrator-Worker pattern successfully requires attention to several critical design aspects that can make the difference between a robust production system and a fragile prototype.

### Task Decomposition Strategy

The quality of task decomposition fundamentally determines system effectiveness. A poorly decomposed task creates misaligned subtasks that workers cannot execute meaningfully. Invest effort in tuning your decomposition prompts with diverse examples. Test decomposition with edge cases like ambiguous requests, multi-domain tasks spanning several specializations, and tasks requiring sequential dependencies between subtasks.

Consider whether decomposition should be fixed or adaptive. Fixed decomposition uses template-based splitting where task types map to predefined subtask structures. This works well for repetitive workflows with consistent patterns. Adaptive decomposition uses the LLM to analyze each unique task and create custom subtasks. This handles variety better but introduces uncertainty in subtask quality and count.

Validation of decomposition outputs proves essential. After generating subtasks, verify they are complete, covering all aspects of the original task without gaps or redundancy. Check that subtasks are independent where possible, minimizing coordination overhead, and appropriately scoped so workers can execute them within reasonable token and time budgets. Failed validation should trigger regeneration with refined prompts or fall back to simpler decomposition strategies.

### Worker Selection and Routing

Naive keyword matching for worker selection quickly breaks down with realistic task diversity. More sophisticated approaches include embedding-based similarity where subtask descriptions are embedded and matched to worker expertise vectors using cosine similarity, learned routing using classifier models trained on historical subtask-worker pairings and their outcome quality, and capability-based selection where workers advertise capabilities as structured metadata and subtasks specify required capabilities.

Dynamic routing introduces latency as each subtask requires selection logic execution. For high-throughput systems, consider caching routing decisions for common subtask patterns. If database query subtasks consistently route to the SQL worker, skip the selection process for recognized patterns.

Handle routing failures gracefully. When no worker clearly matches a subtask, options include delegating to a generalist fallback worker with broad capabilities, requesting decomposition refinement to create more specific subtasks, or splitting the problematic subtask further to create more targetable pieces. Never silently drop subtasks as this creates incomplete results that degrade downstream synthesis.

### Synthesis Complexity

Synthesis represents the most challenging phase in many orchestrator-worker implementations. The orchestrator must combine diverse outputs potentially using different formats, terminologies, and levels of detail into a coherent final result. Poor synthesis creates disjointed outputs that read like concatenated fragments rather than integrated responses.

Effective synthesis prompts provide clear integration goals, specify desired output structure and format, highlight relationships between worker outputs that synthesis should emphasize, and give examples of well-integrated results. Consider multi-stage synthesis for complex tasks where preliminary synthesis combines related outputs before final integration.

Token limits become acute during synthesis when all worker outputs must fit in the synthesis prompt context. Strategies for managing this include summarizing verbose worker outputs before synthesis, synthesizing incrementally by combining outputs in pairs then merging results, and using larger context models specifically for synthesis while employing smaller models for workers.

### Monitoring and Observability

Production orchestrator-worker systems require comprehensive monitoring to diagnose failures and optimize performance. Critical metrics include task decomposition success rates and subtask quality, worker selection accuracy and routing distribution, individual worker success rates and latency, synthesis quality and token consumption, and end-to-end workflow latency and cost.

Implement detailed logging capturing complete execution traces. For each workflow execution, preserve the original task, generated subtasks, worker assignments, individual worker inputs and outputs, synthesis inputs and final output, and timing data for each phase. This enables post-hoc analysis when issues arise and supports continuous improvement through pattern identification.

Alerting should trigger on anomalies like unusually high subtask counts suggesting decomposition problems, worker failures exceeding baseline rates, synthesis timeouts indicating context size issues, and cost spikes from unexpected API usage patterns. Early detection prevents minor issues from cascading into systemic failures.

### Scaling and Resource Management

As orchestrator-worker systems handle increasing load, resource management becomes critical. Worker pools may need autoscaling based on queue depth or latency targets. Consider whether workers should be persistent processes that handle multiple requests or ephemeral instances created per subtask.

Rate limiting protects against API quota exhaustion. Implement per-worker rate limits to prevent any single worker from consuming disproportionate resources, orchestrator-level limits to control total API consumption, and graceful degradation strategies when approaching limits. Queue subtasks rather than failing requests, and prioritize important workflows over background processing.

Connection pooling and request batching can improve efficiency. If your infrastructure supports batch API requests, group multiple independent worker executions into single batch calls to reduce overhead and latency. This works particularly well when orchestrators handle multiple concurrent tasks with overlapping worker requirements.

---

## Testing and Validation Strategies

Orchestrator-worker systems present unique testing challenges due to their distributed nature and the non-deterministic behavior of LLM components. Comprehensive testing requires strategies beyond traditional unit tests.

### Component-Level Testing

Test individual components in isolation before integration. For orchestrators, verify that task decomposition produces expected subtask counts and structures for representative input tasks, handles edge cases like empty inputs or excessively long tasks, and generates valid subtask descriptions that workers can interpret. Mock worker responses to test orchestrator behavior without incurring API costs.

For workers, validate that they correctly interpret various subtask formulations, produce outputs in expected formats, handle errors gracefully when given malformed inputs, and stay within token and latency budgets. Use fixed test prompts to enable regression testing despite LLM non-determinism.

Synthesis components require testing with diverse worker output combinations. Verify that synthesis handles scenarios where workers return varying output lengths from terse to verbose, conflicting information requiring reconciliation, partial failures with missing worker outputs, and outputs in unexpected formats requiring normalization.

### Integration Testing

Integration tests validate that components cooperate correctly. Test complete workflows with known inputs and verify that final outputs meet quality criteria even if exact wording varies due to LLM stochasticity. Use semantic similarity metrics or LLM-based evaluation to assess output quality rather than exact string matching.

Test failure scenarios explicitly. Simulate worker timeouts to verify orchestrator retry and fallback behavior, invalid decompositions to check validation and recovery, and synthesis context overflow to ensure graceful degradation. Systems should fail safely rather than producing incorrect results.

Load testing reveals performance characteristics under realistic conditions. Generate representative task distributions matching production workloads and measure latency, throughput, and cost at various load levels. Identify bottlenecks whether in orchestrator processing, worker capacity, or synthesis complexity that limit scaling.

### Continuous Evaluation

Production monitoring should include ongoing quality evaluation. Sample workflow outputs regularly and assess them against quality rubrics, compare orchestrated results to baseline single-agent performance to ensure the pattern adds value, and track user satisfaction metrics when available to validate real-world effectiveness.

Regression detection catches quality degradation over time. Maintain a test suite of challenging tasks with known good outputs and monitor whether system performance on these benchmarks remains stable. Degradation might indicate that prompt drift, model updates, or code changes have impacted effectiveness.

Use shadow mode testing when evolving the system. Run experimental versions alongside production, compare outputs, and analyze differences before switching traffic. This reduces risk when deploying improvements or migrating to new models.

---

## References

1. LangGraph. *Multi-Agent Workflows.* https://blog.langchain.com/langgraph-multi-agent-workflows/
2. Anthropic. *Building Effective Agents.* https://www.anthropic.com/research/building-effective-agents
3. Microsoft Research. *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation.* 2024.
4. AWS. *Multi-Agent Orchestrator Framework Documentation.* 2024.
5. Confluent. *Four Design Patterns for Event-Driven Multi-Agent Systems.* 2025.

---

### 4.2.5 Hierarchical Workflow

# Hierarchical Workflow Pattern

## Pattern Name and Classification

**Name:** Hierarchical Workflow (Multi-level Orchestration)
**Classification:** Compositional Orchestration Pattern
**Category:** Architectural Pattern

---

## Intent

Structure complex workflows as hierarchies of managers and workers, where high-level orchestrators decompose tasks into subtasks, delegate to specialized sub-orchestrators, and aggregate results, enabling scalable multi-level agent systems.

---

## Also Known As

- Hierarchical Multi-Agent System
- Recursive Orchestration
- Tree-Structured Workflow
- Manager-Worker Hierarchy

---

## Motivation

### Problem

Flat orchestration patterns (Orchestrator-Worker, Sequential) struggle with:
- **Complexity limits:** Too many workers for one orchestrator
- **Cognitive overload:** Single orchestrator managing diverse subtasks
- **Scalability:** Cannot decompose into smaller units
- **Reusability:** Cannot compose workflows from sub-workflows

Example: Building a software product requires:
- Product Manager (top-level)
  - Engineering Manager → Backend team, Frontend team
  - Design Manager → UX team, Visual design team
  - QA Manager → Test automation, Manual testing

### Solution

```text
                CEO Agent
                    │
        ┌───────────┼───────────┐
        │           │           │
    Engineering  Design        QA
    Manager      Manager     Manager
        │           │           │
    ┌───┴───┐   ┌───┴───┐   ┌───┴───┐
  Backend Front  UX   Visual Auto Manual
   Team   Team  Team  Team   Test  Test
```text

Each level:
- Decomposes its task
- Delegates to subordinates
- Aggregates results upward

---

## Structure

### Components

**Root Orchestrator:**
- Top-level task decomposition
- Delegates to sub-orchestrators
- Aggregates final result

**Sub-Orchestrators:**
- Domain-specific decomposition
- Manage specialized worker teams
- Report results to parent

**Workers:**
- Execute atomic tasks
- Specialized implementations
- Report to direct manager

---

## Implementation

**Design approach:** Hierarchical Workflow implements a multi-tier delegation structure where a top-level coordinator delegates to mid-level sub-orchestrators, which in turn delegate to specialized worker agents. This tree structure mirrors organizational hierarchies, enabling efficient handling of complex tasks that span multiple domains. Each tier focuses on appropriate abstraction levels: strategic planning at top, domain coordination in middle, task execution at bottom.

**Key components:**
- `TopLevelOrchestrator`: Strategic coordinator decomposing high-level goals into domain-specific phases
- `SubOrchestrator`: Domain manager handling mid-level coordination within specific areas
- `Worker`: Leaf-level executor performing concrete tasks
- Delegation hierarchy: Top → Sub → Worker with results flowing back up the tree
- Result aggregation: Each tier synthesizes outputs from its subordinates

```python
from typing import List, Dict, Any
import anthropic

class Worker:
    """Leaf-level task executor."""

    def __init__(self, name: str, specialty: str, client: anthropic.Anthropic):
        self.name = name
        self.specialty = specialty
        self.client = client

    def execute(self, task: str) -> str:
        """Execute assigned task."""
        prompt = f"As a {self.specialty}, complete this task:\n{task}"

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


class SubOrchestrator:
    """Mid-level manager of workers."""

    def __init__(self, name: str, domain: str, client: anthropic.Anthropic):
        self.name = name
        self.domain = domain
        self.client = client
        self.workers: List[Worker] = []

    def add_worker(self, worker: Worker):
        """Add worker to team."""
        self.workers.append(worker)

    def delegate(self, task: str) -> Dict[str, str]:
        """Decompose task and delegate to workers."""
        # Decompose into subtasks
        worker_list = ", ".join([w.specialty for w in self.workers])

        prompt = f"""Break down this {self.domain} task into subtasks for these roles: {worker_list}

Task: {task}

Output format:
- [role]: subtask description"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        subtasks = self._parse_subtasks(response.content[0].text)

        # Assign to workers
        results = {}
        for worker in self.workers:
            if worker.specialty in subtasks:
                subtask = subtasks[worker.specialty]
                result = worker.execute(subtask)
                results[worker.name] = result

        return results

    def _parse_subtasks(self, text: str) -> Dict[str, str]:
        """Parse subtask assignments (simplified)."""
        # In production, use structured output
        return {"backend developer": "Build API", "frontend developer": "Build UI"}


class RootOrchestrator:
    """Top-level orchestrator managing sub-orchestrators."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.sub_orchestrators: List[SubOrchestrator] = []

    def add_sub_orchestrator(self, orchestrator: SubOrchestrator):
        """Add sub-orchestrator."""
        self.sub_orchestrators.append(orchestrator)

    def execute(self, goal: str) -> Dict[str, Any]:
        """Execute hierarchical workflow."""
        # Top-level decomposition
        domains = ", ".join([so.domain for so in self.sub_orchestrators])

        prompt = f"""Break down this goal into tasks for these departments: {domains}

Goal: {goal}

Output format:
- [department]: task description"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        tasks = self._parse_tasks(response.content[0].text)

        # Delegate to sub-orchestrators
        all_results = {}
        for sub_orch in self.sub_orchestrators:
            if sub_orch.domain in tasks:
                task = tasks[sub_orch.domain]
                results = sub_orch.delegate(task)
                all_results[sub_orch.name] = results

        # Aggregate results
        return self._aggregate(all_results)

    def _parse_tasks(self, text: str) -> Dict[str, str]:
        """Parse department tasks."""
        return {"engineering": "Build system", "design": "Create mockups"}

    def _aggregate(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate results from all levels."""
        return {
            "status": "completed",
            "results": results
        }


# Usage: Software Product Development
root = RootOrchestrator(api_key="your-key")

# Engineering sub-orchestrator
engineering = SubOrchestrator("Engineering", "engineering", root.client)
engineering.add_worker(Worker("Backend Dev", "backend developer", root.client))
engineering.add_worker(Worker("Frontend Dev", "frontend developer", root.client))

# Design sub-orchestrator
design = SubOrchestrator("Design", "design", root.client)
design.add_worker(Worker("UX Designer", "UX designer", root.client))
design.add_worker(Worker("Visual Designer", "visual designer", root.client))

root.add_sub_orchestrator(engineering)
root.add_sub_orchestrator(design)

# Execute
result = root.execute("Build a todo app with modern UI")
print(result)