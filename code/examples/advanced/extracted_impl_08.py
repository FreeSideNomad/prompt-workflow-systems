"""
Extracted from: Advanced: Conditional Chaining
Original length: 472 lines
Language: python

This is the complete implementation referenced in the guide.
"""

class ConditionalChain(PromptChain):
    """Chain with conditional branching."""

    def add_conditional_prompt(self, name: str, template: str,
                                condition: callable):
        """Add prompt that only runs if condition is met."""
        self.chain.append({
            "name": name,
            "template": template,
            "condition": condition
        })
        return self

    def run(self, initial_input: str) -> Dict[str, str]:
        """Execute chain with conditional steps."""
        state = {"input": initial_input}
        current_output = initial_input

        for prompt_spec in self.chain:
            # Check condition if present
            if "condition" in prompt_spec:
                if not prompt_spec["condition"](state):
                    print(f"[{prompt_spec['name']}] Skipped")
                    continue

            # Execute prompt
            name = prompt_spec["name"]
            template = prompt_spec["template"]
            prompt = template.replace("{input}", current_output)

            response = self.client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )

            current_output = response.content[0].text.strip()
            state[name] = current_output

        state["final_output"] = current_output
        return state


# Usage with conditions
chain = ConditionalChain(api_key="your-key")

chain.add_prompt(
    "check_quality",
    "Rate code quality (1-10):\n{input}"
).add_conditional_prompt(
    "refactor",
    "Refactor this low-quality code:\n{input}",
    condition=lambda state: int(state.get("check_quality", "10")) < 5
)
```text

---

## Implementation Variations

The Prompt Chaining pattern manifests in several distinct forms, each optimized for different use cases and constraints. Understanding these variations helps you select the right approach for your specific requirements.

### Sequential Chain (Linear)

The most straightforward implementation processes steps in strict order without branching. Each prompt receives only the immediate previous output, creating a clean pipeline. This approach works exceptionally well for document processing workflows where the sequence is deterministic: parse raw text, classify document type, extract relevant fields, validate extracted data, format output. The simplicity makes debugging trivial since you can replay any step in isolation. However, this rigid structure becomes a limitation when dealing with conditional logic or when later steps need context from multiple previous stages.

Linear chains excel in scenarios with well-defined transformations. Consider a content generation pipeline: research topic → generate outline → write introduction → develop body sections → craft conclusion → edit for clarity → format for publication. Each step builds naturally on the previous one, and there's rarely a need to skip steps or branch based on intermediate results. The trade-off is inflexibility; if your workflow requires adaptive behavior, you'll need a more sophisticated approach.

### State-Accumulating Chain

Rather than passing only the most recent output forward, this variation maintains a comprehensive state object that accumulates all intermediate results. Each prompt can access any previous step's output, enabling richer context awareness. This proves invaluable for complex analysis tasks where later stages benefit from seeing the complete history. For instance, when debugging code, the final "suggest fixes" prompt can reference both the original code analysis and the bug categorization, even though several other prompts executed in between.

The implementation maintains a dictionary or structured object that grows with each step. While this increases memory overhead, it dramatically improves output quality for tasks requiring holistic understanding. The pattern works particularly well in multi-stage decision making where early insights inform later analysis. Consider a business intelligence workflow: ingest data → identify trends → classify anomalies → correlate events → generate hypotheses → validate findings. The final validation step benefits enormously from accessing the original trend identification alongside the classified anomalies.

### Conditional/Branching Chain

This sophisticated variant introduces control flow logic, allowing the chain to skip steps, branch to alternatives, or loop based on intermediate results. A quality check prompt might determine whether code needs refactoring; if quality scores above threshold, the refactoring step is skipped entirely. This dynamic routing makes chains adaptive and efficient, avoiding unnecessary processing.

Implementing conditional chains requires more infrastructure—you need a robust execution engine that can evaluate conditions and manage branching paths. The complexity pays dividends in production systems handling varied inputs. A customer support workflow might classify inquiry type, then route technical questions through troubleshooting steps while routing billing questions through account verification steps. The two paths converge at a final "format response" stage. When dealing with heterogeneous inputs, this flexibility prevents you from running irrelevant processing on every request, saving both time and API costs.

---

## Consequences

### Benefits
- **Reliability:** Simpler prompts = fewer errors
- **Debuggability:** Inspect each stage's output
- **Modularity:** Reuse/swap individual prompts
- **Transparency:** Clear step-by-step processing

### Drawbacks
- **Latency:** Sequential calls (no parallelization)
- **Cost:** Multiple LLM calls per task
- **Context loss:** Each prompt has limited prior context
- **Error propagation:** Errors compound through chain

---

## Trade-off Analysis

Deploying prompt chaining in production requires careful consideration of performance, cost, and maintenance implications. While the pattern offers significant benefits in reliability and modularity, it introduces challenges that don't exist in monolithic prompt approaches.

### Performance Implications

The sequential nature of chaining creates inherent latency, as each step must complete before the next begins. A five-step chain multiplies your baseline latency by five, plus overhead for state management. For user-facing applications, this can push response times from acceptable to frustrating. A monolithic prompt might return results in 2-3 seconds, while the equivalent chain could take 10-15 seconds. This becomes particularly problematic in interactive applications where users expect near-instant feedback.

However, this latency often buys you improved accuracy and consistency. Anthropic's research shows that well-designed chains can improve task completion rates by 20-30% compared to monolithic prompts attempting the same complex work. The question becomes: is the accuracy gain worth the latency cost? For batch processing, code review, or content generation where quality trumps speed, the answer is usually yes. For real-time chat applications or live customer support, you may need hybrid approaches that combine chaining with caching or parallel processing where possible.

Throughput considerations matter too. Sequential chains can't parallelize across steps, limiting your maximum throughput to the inverse of your chain's total duration. If your chain takes 15 seconds, you max out at 4 completions per minute per executor thread. Scaling requires adding more parallel executors, which brings us to cost implications.

### Cost Considerations

Every link in the chain represents an API call, and those costs accumulate quickly. A five-step chain costs five times what a single prompt would, plus additional token costs for state management if you're passing accumulated context. For high-volume applications, this multiplication can transform a $100/month API bill into $500 or more. The economics force careful optimization: are all steps necessary? Can some steps be handled with simpler, cheaper models or even traditional code?

Intelligent cost optimization looks at step complexity. Your initial classification prompt might work perfectly well with Claude Haiku (the fastest, most affordable model), while only the final synthesis step requires Claude Opus (the most capable model). This hybrid approach can cut costs by 60-70% while maintaining output quality. Similarly, aggressive prompt caching on template text reduces token costs when processing high volumes with similar structures.

The hidden cost lies in development and iteration. Debugging a five-step chain takes more time than debugging one prompt. When output quality degrades, isolating the problematic step requires systematic testing. This engineering time represents real cost that must be factored into total cost of ownership. Teams should plan for 2-3x more prompt engineering effort compared to monolithic approaches.

### Maintenance Burden

Chains create multiple points of failure and dependency. When requirements change—and they always do—you must update multiple prompts while maintaining their compatibility. A change to the output format of step 2 requires updating step 3's expectations. This coupling can make seemingly simple changes cascade into multi-step refactoring efforts.

Versioning becomes critical. In production systems, you'll want to version entire chains atomically so you can roll back all steps together if a new version degrades performance. This requires infrastructure beyond simple prompt storage: you need chain definitions, version control, and deployment pipelines. The operational complexity mirrors traditional software deployment.

Testing burden increases proportionally with chain length. You need test cases for each individual step plus integration tests for complete chains. Edge cases multiply since an unusual output from step 2 might surface a bug in step 4 that never appeared in testing. Comprehensive test coverage becomes both essential and expensive to maintain.

### When NOT to Use This Pattern

Prompt chaining is not always the right choice. Avoid it for simple, well-defined tasks that a single prompt handles reliably. Don't chain for the sake of modularity if one step does the job—you're adding complexity without benefit. Similarly, latency-sensitive applications may not tolerate sequential processing delays. Real-time systems often need monolithic or parallel approaches.

Avoid chaining when error recovery is critical and intermediate failures are unacceptable. If step 3 of 5 fails, what happens? Retrying just that step may not work if non-determinism creates incompatible outputs. Sometimes you need transactional "all or nothing" behavior that chains don't naturally provide. Finally, if your chain has fewer than three steps, question whether you've actually decomposed a complex task or just added unnecessary indirection.

---

## Known Uses

Prompt chaining has become a fundamental pattern across the LLM application landscape, with implementations ranging from open-source frameworks to production enterprise systems. These real-world examples demonstrate both the versatility of the pattern and the practical considerations that emerge at scale.

### LangChain Sequential Chains

LangChain established prompt chaining as a core abstraction in the LLM application development ecosystem. Their `SequentialChain` and `LLMChain` components enable developers to compose multi-step workflows declaratively. The framework handles execution orchestration, state management, and error handling, reducing boilerplate significantly. LangChain Expression Language (LCEL) introduced pipe operators (`|`) that make chains read like Unix pipelines: `prompt | llm | output_parser | next_prompt`. This ergonomic API has influenced design patterns across the ecosystem.

Real-world LangChain deployments include customer feedback analysis systems that chain sentiment detection → key issue extraction → executive summary generation. The modularity allows teams to A/B test individual chain components while keeping others constant. LangChain's widespread adoption means extensive documentation and community examples, making it the go-to starting point for teams new to prompt chaining.

### Anthropic Production Deployments

Anthropic's prompt engineering team has documented numerous customer success stories using chaining. A Fortune 500 financial services company built a tax assistance chatbot that chains document retrieval → relevant code section identification → user question synthesis → final response generation. By breaking the task into discrete steps, they achieved 20% accuracy improvement over their initial monolithic approach and reduced debugging time by 40%.

Another case study involved a healthcare documentation system processing clinical notes. The chain parses unstructured text → classifies note type → extracts patient information → validates against medical records → generates structured output for EHR systems. The structured approach enabled regulatory compliance by making each transformation auditable. When regulators asked "how did you extract this diagnosis code?", the team could point to specific chain steps with logged intermediate outputs.

### Document Processing Pipelines

Microsoft's Azure AI Document Processing Pipeline implements chaining for enterprise document workflows. The system processes invoices, contracts, and forms through: document upload → OCR extraction → classification → field extraction → validation → database insertion. Each step uses specialized models and prompts optimized for its task. Classification uses a lightweight model for speed, while complex contract analysis leverages larger models.

The pipeline handles millions of documents monthly, with sophisticated error recovery at each stage. Failed extractions get routed to human review, but only the specific failed step, not the entire chain. This surgical approach to error handling minimizes human workload while ensuring quality. The production system demonstrates how chaining enables mixed automation: high-confidence steps run fully automated while uncertain steps incorporate human-in-the-loop verification.

### Legal Document Analysis

Research into long legal document classification demonstrates chaining's power for handling context limits. When analyzing 100+ page contracts, a single prompt can't process everything. The solution chains document chunking → per-chunk classification → cross-chunk correlation → final classification synthesis. This "divide and conquer" approach achieved better accuracy than attempting to cram entire documents into prompts, while providing interpretable intermediate results.

The legal domain particularly values explainability; attorneys need to understand *why* a document was classified a certain way. Chained approaches naturally provide this through intermediate outputs: "This contract was classified as high-risk because chunk 3 identified non-standard indemnification clauses (step 1), chunk 7 found unusual termination terms (step 2), and the synthesis step (step 3) determined these combined into material risk."

### Content Generation Workflows

Publishing platforms and content marketing tools employ chaining for SEO-optimized article generation. The typical chain: keyword research → competitive analysis → outline generation → section writing → SEO optimization → fact checking → final polish. By separating concerns, these systems achieve higher quality than single-pass generation. The outline step ensures logical flow before committing to full drafts, while dedicated fact-checking prevents hallucinations from reaching publication.

One content platform reported that their chained approach reduced editing time by 55% compared to outputs from monolithic generation prompts. Editors could review and approve outlines before full writing commenced, catching structural issues early. The modular approach also enabled mixing AI and human contributions: AI generates outlines and drafts, humans write critical sections requiring expertise, AI handles polish and SEO optimization.

### AWS Prescriptive Guidance

AWS published reference architectures for agentic AI systems featuring prompt chaining as a recommended pattern. Their guidance covers implementing chains with AWS Lambda for step execution, DynamoDB for state storage, and Step Functions for orchestration. This cloud-native approach enables massive scale and built-in monitoring. Production implementations handle scenarios like automated data pipeline validation where chaining creates auditable transformations: data ingestion → schema validation → quality checks → anomaly detection → notification generation.

### Information Extraction Research

Academic research on information extraction introduced "classify first, then extract" chaining strategies that outperform single-stage approaches. The paper demonstrated that prompting models to first classify what information types exist in text, then extracting only those types, improves precision and recall. This two-stage chain reduced false positives by 35% compared to direct extraction prompts that attempted to find everything simultaneously.

The research insight—that classification provides useful constraint for extraction—has influenced production systems. Modern entity extraction systems frequently adopt this chained approach, first identifying document structure before extracting specific fields.

### Chatbot Conversation Management

Multi-turn chatbots use implicit chaining where each turn represents a step in an ongoing chain. Conversational state accumulates: understand user intent → gather required information → validate inputs → execute action → format response → update conversation context. While each user message feels like independent interaction, the system maintains a chain of reasoning across the conversation. Sophisticated implementations include conditional branches based on user responses, looping to clarify ambiguous inputs, and fallback paths when the primary chain fails.

These conversational chains demonstrate how the pattern scales beyond simple linear pipelines. State management becomes critical as chains extend across minutes or hours of user interaction, requiring persistent storage and resumption capabilities if connections drop.

---

## Related Patterns

Prompt chaining doesn't exist in isolation; it composes naturally with other patterns and represents one point on a spectrum of workflow orchestration approaches. Understanding how chaining relates to adjacent patterns helps you architect complete systems and choose the right tool for each requirement.

### Composition with Other Patterns

Chaining frequently combines with **Ensemble Methods** where each chain step might invoke multiple prompts in parallel, then aggregate results before proceeding. For example, a content generation chain might run three parallel drafts at the outline stage, vote on the best structure, then continue the chain with the winning outline. This hybrid approach leverages chaining's sequential structure while injecting parallel diversity at critical decision points.

The **ReAct Pattern** (Reasoning + Acting) can be viewed as a specialized form of conditional chaining where the model alternates between reasoning steps and action steps. Each iteration of the loop—observe → reason → act → observe—forms a chain segment, but the number of iterations adapts dynamically based on task complexity. This demonstrates how chaining provides a foundation for more sophisticated agentic behaviors.

**Prompt Routing** (covered in Pattern 12) naturally pairs with chaining. Early chain steps might classify input type, routing to specialized sub-chains for different scenarios. A document processing system might chain classification → routing → (type-specific extraction chain) → validation. The routing step acts as a branch point directing flow into parallel chain families, reconverging at validation.

### Alternative Patterns for Similar Problems

When considering chaining for task decomposition, several alternatives deserve evaluation:

**Monolithic Prompts with Structured Output** represent the simplest alternative. Rather than chaining multiple prompts, you craft one comprehensive prompt with extensive examples and instructions. For moderately complex tasks, this can work surprisingly well with modern frontier models. The key advantage is latency; one API call beats five. The disadvantage emerges at higher complexity where prompts become unwieldy and reliability degrades. If your task fits comfortably in a single prompt with consistent results, skip chaining's overhead.

**Parallel Processing** applies when subtasks don't depend on each other. Instead of chaining extraction → classification → summarization, run all three simultaneously on the input, then combine results. This trades chaining's sequential correctness for parallelism's speed. Frameworks like MapReduce over prompts enable processing large datasets by distributing identical prompts across chunks, then chaining a reduction step. Understanding this alternative helps you identify where parallelism could replace or augment chains.

**Agent Architectures** with planning represent a more sophisticated alternative. Rather than prescribing a fixed chain, agents autonomously plan their approach, executing steps as needed. This offers maximum flexibility but introduces complexity in control and debugging. Chaining occupies a sweet spot: more flexible than monolithic prompts, more controllable than full agents.

### Evolution Path: Simple to Complex

Most successful prompt chaining implementations evolve gradually rather than starting with complex conditional chains. The maturation path typically progresses through predictable stages:

**Stage 1: Linear Sequential Chain** begins with the simplest implementation—fixed steps in rigid order. You're validating whether decomposition helps at all. Keep chains short (3-5 steps) and focus on clarity. Many use cases never need to progress beyond this stage.

**Stage 2: State Accumulation** emerges when you notice later steps performing poorly due to insufficient context. Transitioning from passing only the previous output to maintaining accumulated state usually improves quality noticeably. This stage requires minimal code changes but represents a conceptual shift toward richer context.

**Stage 3: Conditional Logic** appears when you realize some steps aren't always necessary. Rather than running validation steps on data that's already valid, add conditions that skip unnecessary work. This optimization improves both latency and cost, though it complicates testing since you must verify all conditional paths.

**Stage 4: Error Recovery** becomes critical in production. Implement retry logic for transient failures, fallback prompts for quality issues, and graceful degradation when chain steps fail. Mature chains include monitoring and alerting at each step, enabling rapid response to production issues.

**Stage 5: Dynamic Chains** represent the most sophisticated evolution where the chain itself adapts based on runtime conditions. The number of steps, their order, or even the prompts used might vary per execution. This enables handling heterogeneous inputs elegantly but requires robust orchestration infrastructure.

Understanding this evolution helps you avoid over-engineering early while providing a roadmap for growth. Start simple, add complexity only when clear benefits justify the cost.

### Synergy with Sequential Workflow Pattern

The Sequential Workflow pattern (discussed elsewhere) builds upon chaining as a foundation, adding higher-level orchestration concerns like human-in-the-loop approval, external API integration, and complex error handling. Think of chaining as the primitive and workflow as the architecture. Many production systems implement workflows where each step might itself be a prompt chain. This layered approach separates concerns: chains handle LLM-specific logic while workflows orchestrate broader business processes.

### Contrast with Chain-of-Thought

Despite the naming similarity, **Chain-of-Thought** prompting differs fundamentally from prompt chaining. CoT encourages models to show reasoning steps within a single prompt ("Let's think step by step..."), while prompt chaining physically separates steps into multiple prompts. CoT is a prompting technique; chaining is an architectural pattern. They combine effectively: individual prompts within a chain might employ CoT for complex reasoning, getting benefits of both structured decomposition (chaining) and improved reasoning (CoT).

---

## References

1. Wu et al. *Chain Prompting.* ArXiv, 2022.
2. LangChain. *Chains Documentation.* https://python.langchain.com/docs/modules/chains
3. Anthropic. *Prompt Engineering Guide.* https://docs.anthropic.com/claude/docs/prompt-engineering
4. Anthropic. *Chain Complex Prompts for Stronger Performance.* https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/chain-prompts
5. AWS. *Workflow for Prompt Chaining - Agentic AI Patterns.* https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/workflow-for-prompt-chaining.html
6. IBM. *Prompt Chaining with LangChain.* https://www.ibm.com/think/tutorials/prompt-chaining-langchain
7. ACL Anthology. *Classify First, and Then Extract: Prompt Chaining Technique for Information Extraction.* https://aclanthology.org/2024.nllp-1.25/

---

### 4.2.4 Orchestrator-Worker

# Orchestrator-Worker Pattern

## Pattern Name and Classification

**Name:** Orchestrator-Worker (Supervisor-Worker)
**Classification:** Multi-Agent Collaboration Pattern
**Category:** Behavioral Pattern

---

## Intent

Enable complex task completion by decomposing work into subtasks managed by a central orchestrator that delegates to specialized worker agents, coordinates their outputs, and synthesizes results into a cohesive solution.

---

## Also Known As

- Supervisor-Worker Pattern
- Manager-Worker Pattern
- Coordinator-Delegate Pattern
- Hub-and-Spoke Agent Pattern

---

## Motivation

### Problem

Complex tasks require diverse expertise that single agents cannot efficiently provide. A research task might need:
- Web search specialist
- Data analysis expert
- Writing specialist
- Fact-checking agent

A single agent doing all tasks is less effective than specialists.

### Solution

```text
          ┌─────────────────┐
          │  ORCHESTRATOR   │
          │  - Breaks down  │
          │  - Delegates    │
          │  - Synthesizes  │
          └────────┬────────┘
                   │
      ┌────────────┼────────────┐
      │            │            │
      ↓            ↓            ↓
┌──────────┐ ┌──────────┐ ┌──────────┐
│Worker 1  │ │Worker 2  │ │Worker 3  │
│(Search)  │ │(Analyze) │ │(Write)   │
└──────────┘ └──────────┘ └──────────┘
```text

---

## Structure

### Components

**Orchestrator:**
- Receives complex task
- Breaks into subtasks
- Assigns to workers dynamically
- Collects and synthesizes results

**Workers:**
- Specialized for specific subtasks
- Execute independently
- Return results to orchestrator
- May be created dynamically

---

## Implementation

**Design approach:** The Orchestrator-Worker pattern uses a central coordinator that decomposes complex tasks into independent subtasks, delegates them to specialized worker agents, and synthesizes their outputs. This enables parallel execution while maintaining clear separation between planning (orchestrator) and execution (workers). The orchestrator acts as a manager selecting appropriate workers based on subtask requirements.

**Key components:**
- `Orchestrator` class: Central coordinator handling decomposition, delegation, and synthesis
- `Worker` class: Specialized agents with defined expertise areas
- `delegate_task()`: Main workflow orchestrating the decompose-delegate-synthesize cycle
- `_decompose_task()`: Breaks complex tasks into independent subtasks
- `_select_worker()`: Matches subtasks to appropriate workers based on expertise
- `_synthesize_results()`: Combines worker outputs into coherent final result

```python
from typing import List, Dict, Callable
import anthropic

class Worker:
    """Specialized worker agent."""

    def __init__(self, name: str, expertise: str, client: anthropic.Anthropic):
        self.name = name
        self.expertise = expertise
        self.client = client

    def execute(self, subtask: str) -> str:
        """Execute assigned subtask."""
        prompt = f"""You are a {self.expertise} specialist.

Task: {subtask}

Provide your expert analysis/output:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


class Orchestrator:
    """Central coordinator for multi-agent workflow."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.workers: Dict[str, Worker] = {}

    def register_worker(self, name: str, expertise: str):
        """Register a specialized worker."""
        self.workers[name] = Worker(name, expertise, self.client)

    def delegate_task(self, task: str) -> Dict:
        """Orchestrate task completion."""
        # 1. Plan decomposition
        subtasks = self._decompose_task(task)

        # 2. Assign to workers
        results = {}
        for subtask_name, subtask_desc in subtasks.items():
            worker = self._select_worker(subtask_desc)
            print(f"Delegating to {worker.name}: {subtask_desc}")
            results[subtask_name] = worker.execute(subtask_desc)

        # 3. Synthesize
        final_output = self._synthesize_results(task, results)

        return {
            'output': final_output,
            'subtasks': subtasks,
            'worker_outputs': results
        }

    def _decompose_task(self, task: str) -> Dict[str, str]:
        """Break task into subtasks."""
        prompt = f"""Break this task into 2-4 specialized subtasks:

Task: {task}

Format:
SUBTASK_1: [description]
SUBTASK_2: [description]
..."""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse subtasks
        subtasks = {}
        for line in response.content[0].text.strip().split('\n'):
            if line.startswith('SUBTASK_'):
                parts = line.split(':', 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()
                    subtasks[key] = value

        return subtasks

    def _select_worker(self, subtask: str) -> Worker:
        """Select best worker for subtask (simple matching)."""
        # In production: use embeddings or more sophisticated matching
        for worker in self.workers.values():
            if any(word in subtask.lower() for word in worker.expertise.lower().split()):
                return worker

        # Default: return first worker
        return list(self.workers.values())[0]

    def _synthesize_results(self, original_task: str, results: Dict) -> str:
        """Combine worker outputs into final result."""
        results_text = "\n\n".join([
            f"{key}:\n{value}" for key, value in results.items()
        ])

        prompt = f"""Original task: {original_task}

Worker results:
{results_text}

Synthesize into coherent final output:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


# Usage
orchestrator = Orchestrator(api_key="your-key")

# Register specialist workers
orchestrator.register_worker("researcher", "web search and research")
orchestrator.register_worker("analyst", "data analysis and statistics")
orchestrator.register_worker("writer", "technical writing and documentation")

# Delegate complex task
result = orchestrator.delegate_task(
    "Research the top 3 AI trends in 2025, analyze their market impact, and write a summary report"
)

print(result['output'])