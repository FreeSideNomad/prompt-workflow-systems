"""
Extracted from: Document Writing with Quality Tracking
Original length: 611 lines
Language: python

This is the complete implementation referenced in the guide.
"""

class DocumentWriter:
    """Advanced Clarifier-Loop for document writing."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.quality_dimensions = {
            "Accuracy": "Factually correct, no errors",
            "Completeness": "All required sections present",
            "Clarity": "Easy to understand, well-structured",
            "Conciseness": "No unnecessary verbosity",
            "Professional Tone": "Appropriate for audience"
        }

    def write_document(
        self,
        topic: str,
        requirements: List[str],
        target_audience: str
    ) -> Dict:
        """Write document with iterative refinement."""
        print(f"Writing document on: {topic}")
        print(f"Audience: {target_audience}\n")

        draft = self._generate_initial_draft(topic, requirements, target_audience)
        iterations = [{"draft": draft, "iteration": 1}]

        max_iterations = 5
        for i in range(2, max_iterations + 1):
            # Evaluate current draft
            evaluation = self._evaluate_draft(draft, requirements)

            # Track scores
            iterations[-1]["evaluation"] = evaluation

            print(f"\n--- Iteration {i-1} Evaluation ---")
            print(f"Overall Score: {evaluation['overall_score']:.1f}/10")

            for dim, score in evaluation['dimension_scores'].items():
                status = "✓" if score >= 8 else "✗"
                print(f"{status} {dim}: {score:.1f}/10")

            if evaluation['overall_score'] >= 8.5:
                print("\n✓ Quality threshold met!")
                break

            # Generate improved draft
            print(f"\n--- Generating Iteration {i} ---")
            print(f"Addressing: {', '.join(evaluation['improvements_needed'])}")

            draft = self._improve_draft(
                draft,
                evaluation['feedback'],
                evaluation['improvements_needed']
            )

            iterations.append({"draft": draft, "iteration": i})

        return {
            "final_draft": draft,
            "iterations": iterations,
            "total_iterations": len(iterations)
        }

    def _generate_initial_draft(
        self,
        topic: str,
        requirements: List[str],
        audience: str
    ) -> str:
        """Generate first draft."""
        reqs_text = "\n".join([f"- {r}" for r in requirements])

        prompt = f"""Write a document on: {topic}

Target Audience: {audience}

Requirements:
{reqs_text}

Quality Standards:
{chr(10).join([f"- {k}: {v}" for k, v in self.quality_dimensions.items()])}

Write the document:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=3000,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()

    def _evaluate_draft(
        self,
        draft: str,
        requirements: List[str]
    ) -> Dict:
        """Evaluate draft across quality dimensions."""
        reqs_text = "\n".join([f"- {r}" for r in requirements])
        dims_text = "\n".join([f"- {k}: {v}" for k, v in self.quality_dimensions.items()])

        prompt = f"""Evaluate this document draft:

{draft}

Requirements:
{reqs_text}

Quality Dimensions (rate each 0-10):
{dims_text}

Provide scores and specific feedback for improvement.

Format:
SCORES:
- Accuracy: X/10
- Completeness: X/10
- Clarity: X/10
- Conciseness: X/10
- Professional Tone: X/10

IMPROVEMENTS NEEDED:
- [specific improvement 1]
- [specific improvement 2]

FEEDBACK:
[Detailed feedback]"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return self._parse_evaluation_response(response.content[0].text)

    def _parse_evaluation_response(self, text: str) -> Dict:
        """Parse evaluation into structured format."""
        scores = {}
        improvements = []
        feedback = ""

        in_improvements = False
        in_feedback = False

        for line in text.split('\n'):
            line = line.strip()

            if "IMPROVEMENTS NEEDED:" in line:
                in_improvements = True
                in_feedback = False
            elif "FEEDBACK:" in line:
                in_improvements = False
                in_feedback = True
            elif in_improvements and line.startswith('-'):
                improvements.append(line.lstrip('- '))
            elif in_feedback:
                feedback += line + " "
            elif ':' in line and '/10' in line:
                parts = line.split(':')
                if len(parts) == 2:
                    dim = parts[0].strip('- ')
                    try:
                        score = float(parts[1].strip().split('/')[0])
                        scores[dim] = score
                    except:
                        pass

        overall = sum(scores.values()) / len(scores) if scores else 0

        return {
            "dimension_scores": scores,
            "overall_score": overall,
            "improvements_needed": improvements,
            "feedback": feedback.strip()
        }

    def _improve_draft(
        self,
        current_draft: str,
        feedback: str,
        improvements: List[str]
    ) -> str:
        """Improve draft based on feedback."""
        improvements_text = "\n".join([f"- {imp}" for imp in improvements])

        prompt = f"""Improve this draft based on feedback:

Current Draft:
{current_draft}

Feedback:
{feedback}

Specific Improvements Needed:
{improvements_text}

Revise the draft to address all feedback while keeping what works well:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=3000,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


# Usage
writer = DocumentWriter(api_key="your-key")

result = writer.write_document(
    topic="Microservices Best Practices",
    requirements=[
        "Explain what microservices are",
        "List 5 key benefits",
        "Describe 3 common pitfalls",
        "Include a decision framework for adoption"
    ],
    target_audience="Software architects"
)

print(f"\nCompleted in {result['total_iterations']} iterations")
print(f"\nFinal Draft:\n{result['final_draft']}")
```text

---

## Known Uses

The Clarifier-Loop pattern has emerged as a fundamental technique in production AI systems across diverse domains. Real-world implementations demonstrate both the pattern's versatility and the practical considerations that determine success.

### Self-Refine Framework (2023-Present)

One of the earliest and most influential implementations of this pattern is Self-Refine, introduced by researchers in early 2023. Self-Refine demonstrated that even state-of-the-art models like GPT-4 could significantly improve their outputs through iterative self-critique and refinement, without any additional training or fine-tuning.

The framework operates in a simple but effective loop: generate an initial output, evaluate that output against quality criteria, provide specific feedback, and refine based on the feedback. What made Self-Refine particularly notable was its demonstration that a single LLM could serve as both generator and evaluator—the same model critiques its own work and improves it. Across tasks ranging from code optimization to dialogue generation to mathematical reasoning, Self-Refine showed consistent improvements over single-pass generation, often matching or exceeding the performance of larger models through iterative refinement.

Production deployments of Self-Refine-inspired systems report quality improvements of fifteen to thirty percent compared to single-pass generation, measured through both automated metrics and human evaluation. The approach proved especially valuable for code generation, where compile errors and test failures provide concrete feedback that guides refinement.

### LangChain Reflection Agents (2024)

LangChain popularized the Clarifier-Loop pattern through their "Reflection Agents" implementation in LangGraph. This architecture separates the generator and evaluator into distinct nodes in a graph, with explicit feedback edges connecting them. The pattern has become one of LangChain's recommended approaches for building high-quality agents.

LangChain's implementation extends basic Clarifier-Loop with several production enhancements. First, it supports external feedback—the evaluator can incorporate not just the output itself but also tool observations, execution results, or retrieved context. When a code generation agent produces buggy code, the evaluator receives both the code and the error messages from attempting to run it, producing more informed critique.

Second, LangGraph's checkpointing system persists the entire refinement history, enabling powerful debugging capabilities. When an agent produces poor output even after multiple iterations, developers can inspect each draft and the corresponding feedback to understand where the loop went wrong. Did the evaluator provide vague feedback? Did the generator misinterpret clear feedback? This transparency proves invaluable for improving the system.

Third, LangChain enables mixed evaluation strategies. An agent might use LLM-based evaluation for subjective quality dimensions and programmatic checks for objective criteria. A documentation generator could check programmatically for required sections while using an LLM to evaluate clarity and tone.

### CrewAI Content Production (2024)

CrewAI, a framework for building collaborative agent teams, implements Clarifier-Loop through role-based agent design. A typical CrewAI content production workflow assigns three agents: an idea analyst, a writer, and an editor. The analyst creates a content blueprint, the writer drafts the article, and the editor critiques and sends feedback back to the writer for revision.

What makes CrewAI's implementation distinctive is the collaborative framing. Rather than a generic "generator" and "evaluator," agents have specific personas and expertise. The editor agent might be prompted as "a senior editor with expertise in technical communication, known for rigorous standards on clarity and accuracy." This persona-based prompting often produces more consistent, higher-quality feedback than generic evaluation prompts.

Production users of CrewAI for content generation report that the writer-editor loop typically requires two to three iterations to reach publication quality, matching human writing workflows. The editor's feedback patterns are remarkably consistent across documents, establishing a recognizable "house style" that writers learn to anticipate.

### Spring AI Evaluator-Optimizer (2025)

Spring AI, a framework for building AI applications in the Java ecosystem, formally codified the Evaluator-Optimizer pattern as a core agentic workflow. Their implementation provides structured interfaces for both roles, making it easy to swap different evaluation strategies or generation approaches.

Spring AI's implementation emphasizes enterprise requirements: structured logging of all drafts and feedback, metrics collection for monitoring improvement rates, timeout handling to prevent runaway loops, and graceful degradation when quality thresholds aren't met within iteration budgets.

The framework includes pre-built evaluators for common tasks. A code generation evaluator automatically checks for syntax errors, runs tests, and measures code coverage, providing both pass/fail verdicts and specific failure details. A document generation evaluator can verify required sections are present, check reading level against target audience, and flag potential compliance issues.

Production deployments using Spring AI's Evaluator-Optimizer report average iteration counts of 2.4 rounds for code generation tasks and 3.1 rounds for documentation tasks, with quality threshold achievement rates above ninety percent.

### Anthropic Cookbook Examples (2024-2025)

Anthropic's official cookbook includes detailed Evaluator-Optimizer examples demonstrating best practices for the pattern. These examples showcase several advanced techniques that have emerged from Anthropic's work with enterprise customers.

One technique is dynamic quality criteria—adjusting evaluation strictness based on context. Early iterations might use lenient criteria to encourage exploration, with stricter criteria applied in later rounds. This prevents the generator from getting stuck trying to perfect minor details before the overall structure is sound.

Another technique is feedback templating—structuring evaluator output in consistent formats that generators learn to interpret reliably. Rather than free-form critique, the evaluator provides feedback as structured lists: "Strengths: [bullet points], Weaknesses: [bullet points], Priority improvements: [ranked list]." This consistency helps the generator extract actionable guidance even from complex feedback.

Anthropic's examples also demonstrate progressive disclosure of quality criteria. Rather than overwhelming the generator with all quality dimensions at once, early iterations focus on fundamental requirements (correctness, completeness) while later iterations introduce refinements (clarity, style, optimization). This staged approach often converges faster than evaluating all dimensions simultaneously.

### Multi-Agent System Research (2024-2025)

Recent research systems have pushed the Clarifier-Loop pattern toward full autonomy. A December 2024 paper described a multi-agent system that not only generates and evaluates outputs but also autonomously modifies its own evaluation criteria based on task performance. The system includes specialized agents for refinement, execution, evaluation, modification, and documentation, all coordinating through LLM-driven feedback loops.

These research systems demonstrate the pattern's potential for complex domains. In one experiment, the system autonomously optimized a customer support workflow, iteratively testing different response strategies, evaluating customer satisfaction metrics, and refining its approach without human intervention. Over hundreds of iterations, the system achieved performance comparable to human-designed workflows, discovering effective patterns that human designers hadn't considered.

### Customer Support Applications

Production customer support systems increasingly use Clarifier-Loop for response generation. A typical implementation generates an initial response to a customer query, evaluates it against company guidelines and the specific customer context, and refines it before sending. This process happens in seconds, invisible to the customer, but significantly improves response quality.

One enterprise deployment reported that two-iteration refinement reduced escalations to human agents by eighteen percent compared to single-pass generation. The evaluator particularly excelled at catching tone issues—detecting when responses sounded too formal for casual queries or too casual for serious complaints—and guiding the generator toward appropriate communication style.

### Code Generation and Review

GitHub Copilot, Cursor, and similar AI coding assistants have begun incorporating feedback loops similar to Clarifier-Loop. When generating code, these systems increasingly run generated code through linters, type checkers, and tests, using the results as feedback for refinement before presenting the code to developers.

Replit's agent, launched in fall 2024, explicitly uses multi-agent setups with human-in-the-loop at key decision points. While not pure Clarifier-Loop (human feedback replaces some evaluator decisions), the pattern of generate-evaluate-refine structures the entire interaction. Early results suggest that code generated through this iterative process requires thirty to forty percent fewer developer edits compared to single-pass generation.

### Documentation Generation at Scale

Several companies use Clarifier-Loop for maintaining documentation. Box, for instance, uses document transformation workflows that generate documentation from specifications, evaluate completeness and clarity, and refine until quality metrics are met. This automated pipeline processes thousands of documents monthly, maintaining consistency that would be impossible with purely human authoring at that scale.

The system uses a hybrid evaluation approach: programmatic checks ensure all required sections are present and properly formatted, while LLM evaluation assesses clarity, tone, and technical accuracy. Most documents converge in two to three iterations, with complex technical specifications sometimes requiring four or five rounds to meet quality bars.

### Metrics and Outcomes

Across these implementations, several consistent patterns emerge in metrics. Iteration counts typically range from two to four rounds for most tasks, with diminishing returns apparent after the third iteration. Quality improvements from iteration one to two average twenty to thirty-five percent across subjective quality dimensions. Convergence rates—the percentage of tasks that meet quality thresholds within iteration budgets—typically exceed eighty-five percent for well-tuned systems.

Cost implications vary by implementation but generally follow predictable patterns. Two-iteration systems roughly double LLM costs compared to single-pass generation (one generation call, one evaluation call, one refinement call), but this cost increase is usually justified by quality improvements and downstream efficiency gains—fewer customer escalations, less developer editing time, reduced documentation maintenance burden.

---

## Trade-off Analysis

Implementing Clarifier-Loop involves significant architectural decisions with far-reaching implications for system performance, operational costs, and engineering complexity. Understanding these trade-offs helps you determine whether the pattern justifies its overhead for your specific use case.

### Performance and Latency Implications

The most immediate trade-off is latency. Every refinement iteration adds end-to-end delay roughly equal to a complete generation cycle. If single-pass generation takes two seconds, a two-iteration refinement loop will take approximately six seconds—two seconds for initial generation, two for evaluation, and two for refinement. Three iterations pushes this to ten seconds.

For interactive applications where users expect sub-second responses, this latency is prohibitive. A chatbot that takes ten seconds to respond will frustrate users, regardless of output quality. In these scenarios, Clarifier-Loop makes sense only if you can run it asynchronously—generate an initial response immediately, then refine in the background and update the response when ready. This works for some interfaces (like streaming responses that progressively improve) but not for others.

For batch processing or asynchronous workflows, latency matters less. A documentation generation pipeline that processes files overnight can easily afford three-iteration refinement if it improves quality. A code review system that returns feedback within minutes rather than seconds can similarly justify the overhead. The key consideration is whether your SLA permits multi-second delays.

Parallelization opportunities partially mitigate latency costs. Some systems generate multiple candidate drafts in parallel, evaluate all of them, and then refine only the best candidate. This trades additional generation cost for lower latency—you pay for N generations upfront but reduce iteration count. Empirically, generating three candidates in parallel and refining the best one often converges faster than iteratively refining a single candidate.

### Cost Structure and Scalability

Clarifier-Loop's cost structure differs fundamentally from single-pass generation. Token costs scale multiplicatively with iteration count. Each iteration processes the original task description, the previous draft, and the evaluator feedback. Context grows with each round, consuming progressively more tokens.

Consider a documentation task: the initial prompt might be 500 tokens, the first draft 1,500 tokens, evaluation adds 300 tokens of feedback, and the second draft is 1,600 tokens. Generation calls consume 500 tokens (initial) plus 2,300 tokens (prompt + draft + feedback for round two), totaling 2,800 tokens. Evaluation calls add 2,000 tokens (evaluating first draft) plus 2,400 tokens (evaluating second draft). A two-iteration loop consumes roughly 7,200 tokens versus 2,000 for single-pass generation—a 3.6x multiplier.

This multiplier varies with task complexity and refinement depth. Simple tasks with compact outputs have lower multipliers (maybe 2.5x). Complex tasks with lengthy outputs and detailed feedback have higher multipliers (potentially 5x or more). At scale, these differences matter enormously. A system processing one million tasks monthly might see LLM costs increase from ten thousand dollars to thirty-five thousand dollars with two-iteration refinement.

However, cost accounting must include downstream effects. If refinement reduces customer escalations by twenty percent, the savings in human support time might dwarf the additional LLM costs. If it reduces developer editing time by thirty percent, the engineering hours saved justify the expense. If it prevents compliance violations that would trigger regulatory penalties, the risk reduction alone makes it worthwhile. Total cost of ownership analysis often favors Clarifier-Loop despite higher direct LLM expenses.

Scalability concerns arise at high volumes. Rate limits on LLM APIs become constraints faster with iterative patterns—each user interaction generates multiple API calls. A system serving ten thousand concurrent users might need to carefully batch and throttle refinement loops to avoid hitting provider limits. Infrastructure costs for managing stateful iteration loops exceed those for stateless single-pass systems.

### Maintenance and Debugging Complexity

Clarifier-Loop systems are substantially harder to debug than single-pass systems. When output quality is poor, you must diagnose whether the problem lies in the generator's capabilities, the evaluator's criteria, the feedback's actionability, or the generator's interpretation of feedback. Each component can fail independently, and failures interact in complex ways.

A generator might consistently produce poor outputs because the evaluator provides vague, unusable feedback. Or the evaluator might provide excellent feedback that the generator misinterprets. Or both might work well individually but have mismatched assumptions—the evaluator expects formal documentation while the generator optimizes for casual readability. Untangling these failure modes requires examining draft sequences, feedback content, and revision patterns across many examples.

Iteration loops can also enter failure modes that single-pass systems never encounter. Loops might oscillate—draft quality improves in dimension A while worsening in dimension B, then the next iteration reverses this, cycling indefinitely without convergence. Loops might plateau at local optima—reaching "good enough" quality that satisfies some criteria but missing obvious improvements. Loops might diverge—successive drafts get progressively worse as the generator misinterprets feedback.

These failure modes require active monitoring and intervention strategies. Production systems need metrics that track not just final output quality but iteration-by-iteration improvement rates, convergence patterns, and failure classifications. When loops consistently fail to converge for certain task types, you need tooling to analyze failure commonalities and adjust evaluation criteria or feedback formats.

Prompt engineering complexity also increases. You're now engineering at least two prompts—one for the generator and one for the evaluator—and they must be carefully coordinated. Changes to evaluation criteria must consider whether the generator can realistically address the feedback. Changes to generation strategy must consider whether the evaluator will recognize improvements. This interdependence makes prompt iteration more challenging than for independent components.

### Quality Consistency and Predictability

Paradoxically, Clarifier-Loop can reduce output consistency even as it improves average quality. Single-pass generation produces outputs with predictable variance—most are mediocre, some are good, few are excellent. Clarifier-Loop broadens this distribution. Many tasks converge to high quality, but some fail to converge and produce poor outputs despite multiple iterations.

This inconsistency complicates system design. If you need guaranteed minimum quality, you must either set very conservative iteration budgets (potentially wasteful for easy tasks) or implement fallback strategies when loops don't converge. Some systems use human review as a backstop—if automated refinement fails to reach quality thresholds, route to human editors. This hybrid approach maintains quality guarantees but adds operational complexity.

Convergence rates themselves vary unpredictably with task characteristics. Tasks with clear, objective quality criteria (like code that must pass tests) converge reliably. Tasks with subjective criteria (like marketing copy that must be "engaging") converge less reliably. If your application mixes task types, you may need task-specific iteration strategies, further increasing system complexity.

### When NOT to Use This Pattern

Clarifier-Loop is powerful but not universally applicable. Several scenarios argue against its use.

Skip Clarifier-Loop for **low-stakes outputs** where quality improvements don't justify costs. Internal notes, exploratory drafts, and throwaway prototypes rarely benefit from iterative refinement. The engineering and operational overhead exceeds the value of quality gains.

Avoid it for **real-time interactions** requiring sub-second latency. Users won't wait ten seconds for responses, regardless of quality. Consider single-pass generation with more capable models instead—GPT-4o might produce in two seconds what GPT-4o-mini with refinement produces in ten.

Don't use it when **quality criteria are unclear or unstable**. If you can't articulate what "better" means, the evaluator can't provide useful feedback. Investing in clear quality criteria is prerequisite to useful refinement loops. Without them, you'll build oscillating systems that iterate without improving.

Skip it for **tasks with reliable single-pass quality**. Modern frontier models produce excellent outputs for many tasks on first try. Adding refinement loops adds cost and latency without meaningful quality gains. Measure baseline quality first; implement refinement only if there's room for improvement.

Avoid it when **evaluation is unreliable**. If the evaluator can't consistently distinguish good outputs from bad ones, feedback will mislead the generator. This happens when quality is deeply subjective, when evaluators lack domain knowledge, or when evaluation prompts are poorly designed. Reliable evaluation is prerequisite to useful refinement.

Finally, don't use Clarifier-Loop as a **band-aid for poor prompts**. If your generator produces bad outputs because the prompt is vague or misleading, fix the prompt rather than adding refinement loops. Iterative refinement should amplify good baseline generation, not compensate for bad prompting.

### The Sweet Spot

Clarifier-Loop excels in a specific niche: important outputs where quality variance is high, quality criteria are clear, and latency permits multiple iterations. Technical documentation, customer-facing communications, code generation, and content production often fall in this sweet spot. Quick responses, low-stakes outputs, and tasks with unclear quality criteria typically don't.

Start simple. Implement single-pass generation, measure quality, and only add refinement when you have evidence that it improves outcomes enough to justify the costs. When you do implement it, start with two iterations—enough to realize most quality gains without excessive overhead. Add more iterations only for high-stakes tasks where quality justifies the expense.

---

## Related Patterns

Understanding how Clarifier-Loop relates to other agent patterns helps you compose systems that leverage multiple patterns effectively and choose the right pattern for your specific needs.

### Relationship to Reflexion

Clarifier-Loop and Reflexion both employ feedback loops, but serve fundamentally different purposes. Clarifier-Loop focuses on refining a single output through iterative critique—you want the best possible version of this particular document, this specific piece of code, this individual response. Reflexion focuses on learning across tasks—you want the agent to improve its general approach based on past experiences.

In practice, these patterns often compose. A coding agent might use Reflexion to learn debugging strategies from past failures (long-term learning) and Clarifier-Loop to refine each individual code snippet it generates (immediate quality improvement). The Reflexion layer stores insights like "when generating async JavaScript, always check for unhandled promise rejections" while the Clarifier-Loop layer iteratively improves each specific function until it passes tests.

The key distinction is memory and scope. Reflexion maintains episodic memory of past attempts and extracts generalizable lessons. Clarifier-Loop operates on the current task in isolation, discarding draft history once the final version is approved. If your agent needs to get better over time, use Reflexion. If you need each output to be as good as possible, use Clarifier-Loop. If you need both, compose them.

### Relationship to Self-Consistency

Self-Consistency generates multiple independent outputs and selects the best one through voting or ranking. Clarifier-Loop generates one output and iteratively refines it. These approaches tackle quality improvement from opposite angles—parallel diversity versus sequential refinement.

Which works better depends on the problem structure. For tasks with verifiable correct answers (like mathematical reasoning or code that must pass tests), Self-Consistency often outperforms Clarifier-Loop. Generating ten independent solutions and selecting the one that most frequently arrives at the same answer leverages wisdom-of-crowds effects. For tasks with subjective quality criteria (like documentation clarity or marketing copy effectiveness), Clarifier-Loop typically wins. There's no single "correct" documentation structure, but iterative refinement based on specific feedback can systematically improve clarity.

Some production systems combine both patterns: generate three candidate drafts using Self-Consistency, evaluate all three, then use Clarifier-Loop to refine the highest-scoring candidate. This hybrid captures benefits of both diversity and refinement, at the cost of substantial computational overhead.

### Relationship to Planner-Executor-Critic

Planner-Executor-Critic (PEC) superficially resembles Clarifier-Loop—both have generator and evaluator roles, both involve iteration and feedback. However, they address different problems. PEC separates planning from execution, adding a critique layer to evaluate results and optionally replan. Clarifier-Loop doesn't distinguish planning from execution; it simply generates output and iteratively refines it.

PEC shines for complex, multi-step tasks where planning quality determines success—like orchestrating API calls, managing multi-stage workflows, or coordinating multiple tools. Clarifier-Loop excels for quality-critical output generation where the task is clear but execution quality varies—like writing documentation, generating code, or composing responses.

You can compose these patterns: use PEC to plan and execute a complex task, then use Clarifier-Loop to refine the final output. A research assistant might use PEC to plan a search strategy (what to search, which sources to prioritize, how to synthesize findings), execute the searches, and critique whether the plan found sufficient information. Once information gathering is complete, Clarifier-Loop refines the final research summary through iterative editing.

### Composition with Chain-of-Thought

Chain-of-Thought (CoT) prompting improves reasoning by having the model articulate its thinking process. Clarifier-Loop can incorporate CoT in both the generator and evaluator. A generator using CoT might explain its writing decisions: "I'll start with an overview because readers need context before details." An evaluator using CoT might articulate its assessment: "The introduction is clear (score: 9/10) because it defines all key terms before using them."

This composition produces better results than either pattern alone. CoT helps the generator make more deliberate choices, producing higher-quality initial drafts. CoT helps the evaluator provide more insightful feedback, explaining not just what's wrong but why. The generator can then use the evaluator's reasoning to understand feedback more deeply, leading to more effective revisions.

Production systems often implement this by including "reasoning" fields in both generation and evaluation prompts: "Before generating the document, briefly explain your approach. Before scoring the draft, explain your assessment of each quality dimension."

### Alternatives and When to Choose Them

Several patterns address quality improvement through different mechanisms, and choosing between them requires understanding their trade-offs.

**Single-pass generation with more capable models** trades model cost for simplicity. Instead of using GPT-4o-mini with three-iteration refinement, use GPT-4o or Claude Opus with single-pass generation. If the more capable model produces sufficiently high quality on first try, you eliminate iteration complexity, reduce latency, and potentially even reduce costs (one call to an expensive model versus multiple calls to cheaper models).

**Human-in-the-loop review** provides higher quality feedback than any automated evaluator but doesn't scale. For critical outputs produced infrequently—like regulatory filings, major announcements, or high-stakes communications—human review beats Clarifier-Loop. For outputs produced at scale—like customer support responses, code generation, or documentation—Clarifier-Loop's automation is essential.

**Retrieval-Augmented Generation (RAG)** improves quality by grounding generation in retrieved examples rather than iterative refinement. If you have a corpus of high-quality past outputs, RAG can help the generator produce good output on first try by showing it relevant examples. This approach complements Clarifier-Loop—use RAG to improve initial draft quality, then use Clarifier-Loop to refine the RAG-enhanced output.

**Fine-tuning** bakes quality improvements into model weights rather than achieving them through iteration. If you repeatedly perform the same type of task with consistent quality criteria, fine-tuning might be more efficient than running Clarifier-Loop for every instance. However, fine-tuning requires substantial training data, doesn't adapt quickly to changing requirements, and involves ongoing model management. Clarifier-Loop works immediately with off-the-shelf models and adapts instantly to new quality criteria.

### Evolution and Progression

Clarifier-Loop often emerges naturally in system evolution. Teams typically start with single-pass generation, observe quality issues, add basic evaluation, then gradually introduce refinement loops. This progression reflects growing sophistication: first make it work, then make it good.

As systems mature, Clarifier-Loop often evolves toward more sophisticated variants. Simple two-iteration loops expand to include conditional iteration (continue refining only dimensions that need improvement), parallel refinement (multiple generators proposing different improvements), or hierarchical refinement (coarse-grained refinement followed by fine-grained polishing).

Eventually, some teams move beyond Clarifier-Loop toward more automated approaches—Reflexion for learning across tasks, fine-tuning to internalize quality patterns, or adversarial training where the evaluator becomes increasingly sophisticated. These advanced patterns build on Clarifier-Loop's foundation, incorporating its core insight that iteration with feedback improves quality while addressing its limitations around cost and complexity.

---

## References

1. LangChain. *Evaluator-Optimizer Workflow.* https://blog.langchain.com/how-to-think-about-agent-frameworks/

2. Google. *Agent Loop Patterns.* https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/

3. Anthropic. *Building Effective Agents.* https://www.anthropic.com/research/building-effective-agents

4. Agent Development Patterns. *Clarifier-Loop.* https://www.philschmid.de/agentic-pattern

---

### 4.3.2 Modular Prompt Packs (Skills)

# Modular Prompt Packs (Skills) Pattern

## Pattern Name and Classification

**Name:** Modular Prompt Packs (Skills)
**Classification:** Modularity and Composition Pattern
**Category:** Structural Pattern

---

## Intent

Enable reusable, composable, and portable agent capabilities through self-contained folders of instructions, examples, and resources that can be dynamically loaded and combined, allowing agents to specialize on-demand without retraining while maintaining consistency across platforms.

---

## Also Known As

- Skills Pattern
- Prompt Modules
- Capability Packs
- Agent Skills
- Dynamic Expertise Loading

---

## Motivation

### Problem Scenario

You're building an AI assistant that needs to handle diverse tasks:
- Excel spreadsheet manipulation
- PowerPoint generation
- Code review
- Brand guideline enforcement
- Customer support responses

**Traditional approaches fail:**

1. **Monolithic Prompts:**
```yaml
System: You are an assistant that can do Excel, PowerPoint,
code review, brand guidelines, and customer support...
[10,000 token mega-prompt that's hard to maintain]
```text
- Unwieldy
- Hard to update
- Cannot be shared
- All or nothing loading

2. **Separate Agents:**
```text
excel_agent = Agent(excel_instructions)
ppt_agent = Agent(ppt_instructions)
code_agent = Agent(code_instructions)
...
```text
- Duplication across projects
- No portability
- Hard to compose
- Reinventing the wheel

### Solution

Package capabilities as modular skills:

```text
/skills/
├── excel-manipulation/
│   ├── SKILL.md          # Instructions, examples
│   ├── formulas.json     # Reference data
│   └── examples/
│       └── sample.xlsx
├── powerpoint-generation/
│   ├── SKILL.md
│   └── templates/
├── code-review/
│   ├── SKILL.md
│   └── checklist.md
└── brand-guidelines/
    ├── SKILL.md
    ├── style-guide.pdf
    └── examples.md
```bash

**Benefits:**
- **Composable:** Load excel + brand-guidelines together
- **Portable:** Same skill works across Claude.ai, Claude Code, API
- **Efficient:** Progressive disclosure (only load when needed)
- **Maintainable:** Update skill file, changes propagate everywhere
- **Shareable:** Distribute skills across teams/projects

---

## Applicability

Use Modular Prompt Packs when:

- **Multiple specialized capabilities needed:** Agent must handle diverse tasks
- **Want reusability:** Same expertise across projects
- **Team collaboration:** Share capabilities across developers
- **Dynamic loading beneficial:** Only load what's needed
- **Portable solutions:** Same code across platforms/contexts
- **Maintainability important:** Centralize expertise management
- **Combination valuable:** Skills stack together

Do NOT use when:
- **Single, simple task:** Overhead not justified
- **Highly contextual:** Cannot be generalized
- **Tightly coupled:** Skills cannot be separated
- **Extremely dynamic:** Requirements change too fast to package

---

## Structure

### Skill Package Architecture

```text
skill-name/
├── SKILL.md              # Required: Core definition
│   ├── YAML Frontmatter  # Metadata
│   │   ├── name          # Unique identifier
│   │   └── description   # What skill does
│   └── Markdown Body     # Instructions, examples
├── resources/            # Optional: Supporting files
│   ├── data.json
│   ├── reference.pdf
│   └── templates/
├── examples/             # Optional: Demonstration files
│   └── sample-output.xlsx
└── scripts/              # Optional: Executable code
    └── helper.py
```yaml

### SKILL.md Format

```markdown
---
name: skill-identifier
description: Clear explanation of what this skill enables
---

# Skill Name

## What This Skill Does
[Clear description]

## When to Use
[Situations where skill applies]

## Instructions
[Step-by-step guidance for agent]

## Examples
[Concrete demonstrations]

## Important Notes
[Edge cases, limitations, tips]