# Clarifier-Loop Pattern

## Pattern Name and Classification

**Name:** Clarifier-Loop (Evaluator-Optimizer)
**Classification:** Iterative Refinement Pattern
**Category:** Behavioral Pattern

---

## Intent

Enable iterative quality improvement by pairing a generator agent with an evaluator agent in a feedback loop, where the evaluator provides specific critiques that the generator uses to progressively refine outputs until quality criteria are met.

---

## Also Known As

- Evaluator-Optimizer Pattern
- Writer-Critic Loop
- Iterative Refinement Pattern
- Feedback Loop Pattern
- Generator-Reviewer Cycle

---

## Motivation

### Problem Scenario

You're building a technical documentation generator. The first draft is often incomplete:

**First Draft (Generator alone):**
```markdown
# API Documentation

This API allows you to create users.

POST /users
Body: { name, email }
```

**Problems:**
- Missing authentication details
- No error codes documented
- Missing field validations
- No examples
- Incomplete

**Using single-pass generation:**
- No mechanism for improvement
- Quality depends entirely on initial prompt
- Cannot catch omissions
- No systematic review

### Solution

Implement a generator-evaluator feedback loop:

```
┌─────────────────┐
│   GENERATOR     │ "Generate API docs..."
│   (Writer)      │
└────────┬────────┘
         │ Draft 1: Basic structure, missing details
         ↓
┌─────────────────┐
│   EVALUATOR     │ "Missing: auth headers, error codes,
│   (Critic)      │  field validations, examples"
└────────┬────────┘
         │ Critique with specifics
         ↓
┌─────────────────┐
│   GENERATOR     │ "Add auth section, error codes..."
│   (Revision)    │
└────────┬────────┘
         │ Draft 2: Improved, still missing examples
         ↓
┌─────────────────┐
│   EVALUATOR     │ "Better! Still need code examples"
└────────┬────────┘
         │ Critique
         ↓
┌─────────────────┐
│   GENERATOR     │ "Add curl examples..."
│   (Final)       │
└────────┬────────┘
         │ Draft 3: Complete ✓
         ↓
┌─────────────────┐
│   EVALUATOR     │ "Approved! Meets all criteria"
└─────────────────┘
```

Through iterative critique and refinement, output quality systematically improves.

---

## Applicability

Use Clarifier-Loop when:

- **Quality criteria are clear:** Can define what "good" looks like
- **Iterative refinement valuable:** First draft is rarely perfect
- **Specific feedback needed:** Generic "try again" insufficient
- **Multiple quality dimensions:** Accuracy, completeness, clarity, style, etc.
- **Expert review beneficial:** Human-like critique improves output
- **Can afford iterations:** 2-4 rounds acceptable

Do NOT use when:
- **Single-pass sufficient:** Output quality already high
- **No clear quality criteria:** Cannot define "better"
- **Extremely tight latency:** Iterations too slow
- **Simple pass/fail:** Binary evaluation (use Planner-Executor-Critic instead)
- **Output is creative/subjective:** No objective improvement metric

---

## Structure

### Architectural Diagram

```
                User Request
                     │
                     ↓
         ┌───────────────────────┐
         │   Initial Prompt      │
         │   + Quality Criteria  │
         └───────────┬───────────┘
                     │
                     ↓
┌────────────────────────────────────────────┐
│  GENERATION-EVALUATION LOOP                │
│                                            │
│  ┌──────────────────┐                     │
│  │  Generator Agent │                     │
│  │  (Writer)        │                     │
│  └────────┬─────────┘                     │
│           │ Output Draft                  │
│           ↓                               │
│  ┌──────────────────┐                     │
│  │ Evaluator Agent  │                     │
│  │ (Critic)         │                     │
│  └────────┬─────────┘                     │
│           │                               │
│      ┌────┴────┐                          │
│      │         │                          │
│  Approved  Not Approved                   │
│      │         │                          │
│      │    Feedback + Suggestions          │
│      │         │                          │
│      │         └──→ [Loop back to         │
│      │              Generator with        │
│      │              critique]             │
│      │                                    │
│      └──→ [Exit: Approved Output]        │
│                                            │
└────────────────────────────────────────────┘
```

### Sequence Flow

```
1. User provides task + quality criteria

2. Generator creates initial draft

3. Evaluator reviews against criteria
   ├─ If meets criteria → Done
   └─ If not → Provide specific feedback

4. Generator revises based on feedback

5. Repeat steps 3-4 until:
   - Quality criteria met, OR
   - Max iterations reached

6. Return final output (+ metadata)
```

---

## Participants

### 1. Generator Agent (Writer)
**Responsibilities:**
- Create initial draft
- Accept feedback from Evaluator
- Revise output based on critique
- Incorporate specific suggestions
- Track revision history

**Characteristics:**
- Can use generalist or specialized model
- Focuses on content creation
- Responds to actionable feedback

### 2. Evaluator Agent (Critic)
**Responsibilities:**
- Review output against quality criteria
- Identify gaps, errors, omissions
- Provide specific, actionable feedback
- Decide when quality threshold is met
- Rate/score output quality

**Characteristics:**
- May use same or different model than Generator
- Needs clear evaluation rubric
- Provides constructive criticism

### 3. Loop Controller
**Responsibilities:**
- Orchestrate generator-evaluator cycle
- Track iteration count
- Manage state (drafts, critiques)
- Enforce max iterations
- Return final output

### 4. Quality Criteria (Configuration)
**Responsibilities:**
- Define what "good" means
- Checklist of requirements
- Scoring rubric
- Examples of quality outputs

---

## Collaborations

### Normal Flow (Success)

1. **User** provides task to **Loop Controller**
2. **Controller** sends task to **Generator**
3. **Generator** creates Draft 1
4. **Controller** sends draft to **Evaluator**
5. **Evaluator** reviews, provides feedback
6. **Controller** sends feedback to **Generator**
7. **Generator** creates Draft 2
8. **Controller** sends draft to **Evaluator**
9. **Evaluator** approves
10. **Controller** returns final output to **User**

### Sequence Diagram

```
User  Controller  Generator  Evaluator
 |        |          |           |
 |--task->|          |           |
 |        |--create->|           |
 |        |          |           |
 |        |<-draft1--|           |
 |        |--review------------->|
 |        |<-feedback------------|
 |        |          |           |
 |        |--revise->|           |
 |        |  (with   |           |
 |        | feedback)|           |
 |        |          |           |
 |        |<-draft2--|           |
 |        |--review------------->|
 |        |<-feedback------------|
 |        |          |           |
 |        |--revise->|           |
 |        |<-draft3--|           |
 |        |--review------------->|
 |        |<-approved------------|
 |        |          |           |
 |<-final-|          |           |
```

### Feedback Loop Detail

```
Draft N
   ↓
Evaluate
   ↓
Quality Score: 6/10
Feedback:
  ✗ Missing authentication
  ✗ No error codes
  ✓ Good structure
  ⚠ Examples needed
   ↓
Revise Draft N+1
   ↓
Evaluate
   ↓
Quality Score: 8/10
Feedback:
  ✓ Auth added
  ✓ Error codes added
  ✓ Good structure
  ⚠ Examples still brief
   ↓
Revise Draft N+2
   ↓
Evaluate
   ↓
Quality Score: 9.5/10
✓ APPROVED
```

---

## Consequences

### Benefits

1. **Systematic Quality Improvement:**
   - Each iteration addresses specific gaps
   - Measurable progress toward criteria
   - Converges to quality threshold

2. **Actionable Feedback:**
   - Not just "try again" but specific issues
   - Generator knows what to fix
   - Reduces trial-and-error

3. **Separation of Concerns:**
   - Generator focuses on creation
   - Evaluator focuses on quality
   - Each agent has clear role

4. **Transparency:**
   - Can inspect each draft
   - See evolution of output
   - Understand what was improved

5. **Flexible Quality Control:**
   - Easy to adjust criteria
   - Can tune number of iterations
   - Works across content types

6. **Cost-Effective:**
   - More efficient than regenerating from scratch
   - Iterative improvement cheaper than perfect first-shot
   - Can use smaller models for evaluation

### Drawbacks

1. **Multiple LLM Calls:**
   - 2N calls for N iterations (generate + evaluate each round)
   - Higher cost than single-pass
   - Increased latency

2. **Convergence Not Guaranteed:**
   - May not reach quality threshold
   - Generator might not understand feedback
   - Can get stuck in local optima

3. **Evaluation Quality Critical:**
   - Poor evaluator → poor guidance
   - Inconsistent criteria → thrashing
   - Too strict → endless iterations

4. **Feedback Loop Design:**
   - Requires well-designed evaluation rubric
   - Feedback must be actionable
   - Need good stopping criteria

5. **Diminishing Returns:**
   - Early iterations improve most
   - Later iterations may barely improve
   - Need max iteration limit

---

## Implementation

### Basic Python Implementation

```python
# Simplified for illustration
# Full implementation: code/examples/07-clarifier-loop/basic_clarifier_loop.py

from typing import List, Dict, Optional
from dataclasses import dataclass
import anthropic
class Draft:
class EvaluationResult:
class ClarifierLoop:
    def __init__(
        approval_threshold: float = 8.0,
        max_iterations: int = 4,
        generator_model: str = "claude-sonnet-4-5",
        evaluator_model: str = "claude-sonnet-4-5"
        self.client = anthropic.Anthropic(api_key=api_key)
    def generate_and_refine(
    def _generate_initial(
    def _revise(
    def _evaluate(
    def _parse_evaluation(self, text: str) -> EvaluationResult:
def documentation_example():
```

---

## Implementation Variations

The Clarifier-Loop pattern can be implemented in several different ways, each suited to specific quality requirements and resource constraints. Understanding these variations helps you design feedback systems that balance improvement potential, cost efficiency, and convergence reliability.

### Evaluation Criteria: Structured vs Holistic

The most fundamental variation lies in how you define quality criteria for the evaluator. This choice profoundly impacts both the feedback quality and the generator's ability to improve.

**Structured criteria** break quality into discrete dimensions with explicit rubrics. A documentation evaluator might score completeness (0-10), technical accuracy (0-10), clarity (0-10), and example quality (0-10) independently. This approach provides granular feedback—the generator knows precisely which dimension needs work. When the evaluator scores completeness at 9/10 but clarity at 5/10, the generator can focus its revision energy specifically on clarifying explanations while preserving the comprehensive coverage it already achieved.

Structured evaluation shines when quality has well-defined, separable dimensions. API documentation naturally divides into endpoint coverage, authentication details, error codes, and examples. Code review separates into correctness, style compliance, performance, and maintainability. Each dimension can be evaluated independently, producing actionable feedback.

**Holistic criteria** evaluate overall quality without explicit decomposition. The evaluator provides natural language feedback about what works and what doesn't, similar to how a human reviewer might comment "this explanation feels rushed" or "the examples don't match the use case." Holistic evaluation works well when quality is emergent and hard to decompose—like narrative flow in creative writing, tone appropriateness in marketing copy, or architectural elegance in system design.

The trade-off is precision versus flexibility. Structured criteria ensure consistent, comparable feedback across iterations but can feel mechanical. Holistic criteria capture subtle quality aspects but may produce inconsistent feedback or vague suggestions. Production systems often combine both: structured scoring for objective dimensions (completeness, accuracy) and holistic feedback for subjective aspects (clarity, tone).

### Feedback Mechanisms: Scores vs Critiques vs Examples

How the evaluator communicates with the generator significantly impacts improvement rates and convergence speed.

**Score-based feedback** provides numerical ratings, often across multiple dimensions. The evaluator returns scores like "Completeness: 7/10, Accuracy: 9/10, Clarity: 5/10" with minimal explanation. This concise format keeps context windows small and makes stopping criteria obvious—continue until all scores exceed thresholds. However, scores alone rarely provide enough information for effective revision. A generator that receives "Clarity: 5/10" doesn't know whether to simplify vocabulary, add examples, restructure paragraphs, or all three.

**Critique-based feedback** supplements scores with specific observations. The evaluator might note "Clarity: 5/10 - Technical terms like 'idempotency' lack definitions. Paragraph 3 contains three concepts that should be separate sections. No visual examples provided." This actionable feedback enables targeted improvements. The generator knows exactly what to fix, not just that clarity is insufficient.

**Example-based feedback** goes further by showing the generator what good looks like. The evaluator might retrieve a similar high-quality document from a database and include it in the feedback: "Your authentication section is sparse. Compare to this example that explains both theory and practice with code samples." This approach is particularly effective when the generator struggles to interpret abstract critique. Seeing a concrete example often clarifies expectations better than verbal description.

Production implementations frequently use hybrid approaches: scores determine whether to continue iterating, critiques identify what needs improvement, and examples are retrieved selectively when scores remain low after multiple iterations. This progression conserves context window space while ensuring the generator eventually receives the guidance it needs.

### Stopping Conditions: Threshold vs Convergence vs Budget

Determining when to exit the refinement loop dramatically affects both output quality and resource consumption.

**Threshold-based stopping** exits when quality metrics exceed predefined levels. If the approval threshold is 8.5/10 and the evaluator scores the current draft at 8.7/10, the loop terminates successfully. This approach provides clear quality guarantees—you know every output met the minimum bar. However, it can waste resources if quality quickly reaches 9.5/10 in iteration two but the system continues iterating due to unrelated low scores in minor dimensions.

**Convergence-based stopping** terminates when successive iterations show diminishing improvement. If draft N scores 7.2/10 and draft N+1 scores 7.25/10, the incremental gain of 0.05 suggests the loop has plateaued. Continuing further iterations will likely consume resources without meaningful quality increase. This approach respects the principle of diminishing returns but requires tracking improvement velocity and setting convergence thresholds carefully—too sensitive and you stop prematurely, too lenient and you waste iterations.

**Budget-based stopping** simply limits maximum iterations regardless of quality achieved. After four rounds, return the best draft even if it didn't meet thresholds. This guarantees bounded latency and cost but sacrifices quality consistency. Some outputs will be excellent, others mediocre, depending on how quickly the generator improved.

Most production systems combine approaches: continue until quality thresholds are met OR convergence is detected OR maximum iterations are reached. This ensures both quality goals when achievable and predictable resource consumption when they're not. Advanced implementations add adaptive budgets—allocate more iterations to high-stakes tasks (customer-facing documentation) and fewer to low-stakes ones (internal notes).

### Model Selection: Same vs Different Models

Should the generator and evaluator use the same model or different ones? This seemingly simple question has nuanced implications for cost, quality, and diversity.

**Same-model setups** use identical models for both roles, differing only in prompts. Claude Sonnet 4 generates the draft, then Claude Sonnet 4 evaluates it. This approach is simple, requires only one model API, and ensures the evaluator understands the generator's capabilities and limitations. The evaluator implicitly knows what the generator can realistically achieve because they share the same underlying intelligence.

However, same-model setups can suffer from blind spots. If the generator consistently makes a certain type of error, the evaluator might share the same bias and fail to detect it. Both might, for example, overlook a subtle security vulnerability or accept technically incorrect explanations that sound plausible.

**Different-model setups** use distinct models for generation and evaluation. A common pattern uses a larger, more capable model as the evaluator and a smaller, faster model as the generator. GPT-4o might evaluate drafts produced by GPT-4o-mini, or Claude Opus might evaluate Claude Sonnet outputs. This asymmetry provides several benefits: the evaluator can detect errors the generator's capabilities made likely, evaluation with a powerful model ensures rigorous quality checking, and cost is controlled since generation happens with the cheaper model.

The trade-off is complexity and cost. Running two different models requires managing two API connections, potentially two separate providers, and the evaluator calls (though fewer in number) use the more expensive model. Empirically, quality improvements from model asymmetry appear most significant when the generator model is substantially weaker—using Haiku with Opus evaluation. When both models are already highly capable, same-model setups often suffice.

### When to Use Each Variation

Choose **structured criteria with score-based feedback** when quality dimensions are well-defined and separable, and you need consistent, repeatable evaluation across many similar tasks. This works well for technical documentation, code review, and standardized report generation.

Choose **holistic criteria with critique-based feedback** when quality is emergent and context-dependent—creative writing, marketing copy, strategic planning documents. The flexibility of natural language feedback captures nuances that structured rubrics miss.

Choose **threshold-based stopping** when quality guarantees matter more than efficiency—customer-facing content, compliance documents, critical infrastructure code. You're willing to pay for extra iterations to ensure every output meets standards.

Choose **convergence-based stopping** when you want to optimize for efficiency while still achieving good quality—internal documentation, draft reports, exploratory analysis. You'll accept "good enough" if "excellent" requires disproportionate effort.

Choose **different models** when the task is high-stakes or when you're using a smaller generator model for cost reasons but still want rigorous quality checking. Use the same model when simplicity matters more and both generator and evaluator are already capable enough for the task.

---

## Sample Code

### Document Writing with Quality Tracking

```python
#!/usr/bin/env python3
"""
Basic Clarifier-Loop example.

Demonstrates iterative refinement using a
generator-evaluator feedback loop.
"""

import sys
import os
from typing import Dict, Tuple
from dotenv import load_dotenv

from common import create_client


class ClarifierLoop:
    """Simple Clarifier-Loop implementation."""

    def __init__(
        self,
        quality_criteria: Dict[str, str],
        approval_threshold: float = 8.0,
        max_iterations: int = 3,
    ):
        """
        Initialize Clarifier-Loop.

        Args:
            quality_criteria: Dict of criterion -> description
            approval_threshold: Score needed (0-10)
            max_iterations: Max refinement rounds
        """
        self.criteria = quality_criteria
        self.threshold = approval_threshold
        self.max_iterations = max_iterations
        self.client = create_client()

    def generate_and_refine(self, task: str) -> dict:
        """
        Generate and iteratively refine output.

        Args:
            task: The task to complete

        Returns:
            dict with final output and metadata
        """
        print(
            f"Starting Clarifier-Loop "
            f"(max {self.max_iterations} iterations)"
        )
        print("=" * 70)

        drafts = []

        for iteration in range(1, self.max_iterations + 1):
            print(f"\n--- Iteration {iteration} ---")

            # Generate or revise
            if iteration == 1:
                content = self._generate_initial(task)
            else:
                content = self._revise(
                    task,
                    drafts[-1]["content"],
                    drafts[-1]["feedback"],
                )

            # Evaluate
            approved, score, feedback = self._evaluate(content, task)

            drafts.append({
                "content": content,
                "score": score,
                "feedback": feedback,
                "approved": approved,
            })

            print(f"\nScore: {score:.1f}/10")
            print(f"Approved: {approved}")
            if not approved:
                print(f"Feedback: {feedback}")

            if approved:
                return {
                    "final_output": content,
                    "iterations": iteration,
                    "drafts": drafts,
                    "approved": True,
                    "final_score": score,
                }

        # Max iterations reached
        return {
            "final_output": drafts[-1]["content"],
            "iterations": self.max_iterations,
            "drafts": drafts,
            "approved": False,
            "final_score": drafts[-1]["score"],
        }

    def _generate_initial(self, task: str) -> str:
        """Generate initial draft."""
        print("Generating initial draft...")

        criteria_text = "\n".join(
            [f"- {k}: {v}" for k, v in self.criteria.items()]
        )

        prompt = f"""Task: {task}

Quality Criteria:
{criteria_text}

Generate output that meets these criteria:
"""

        response = self.client.complete(
            prompt=prompt, temperature=0.5, max_tokens=1024
        )

        return response

    def _revise(self, task: str, previous_draft: str, feedback: str) -> str:
        """Revise draft based on feedback."""
        print("Revising based on feedback...")

        prompt = f"""Task: {task}

Previous Draft:
{previous_draft}

Feedback from Evaluator:
{feedback}

Revise the draft to address all feedback points.
Improve where needed but keep what works well:
"""

        response = self.client.complete(
            prompt=prompt, temperature=0.5, max_tokens=1024
        )

        return response

    def _evaluate(self, content: str, task: str) -> Tuple[bool, float, str]:
        """Evaluate content quality."""
        print("Evaluating draft...")

        criteria_text = "\n".join(
            [f"- {k}: {v}" for k, v in self.criteria.items()]
        )

        prompt = f"""Evaluate this output for: {task}

Output:
{content}

Quality Criteria:
{criteria_text}

Provide:
1. SCORE: Rate 0-10 overall quality
2. ASSESSMENT: For each criterion, state if met (✓) or not (✗)
3. FEEDBACK: Specific improvements needed
   (or "Excellent work" if approved)

Approval threshold: {self.threshold}/10

Format:
SCORE: [number]
ASSESSMENT:
- [criterion 1]: ✓/✗ [note]
- [criterion 2]: ✓/✗ [note]
FEEDBACK: [specific improvements or approval]
"""

        response = self.client.complete(
            prompt=prompt, temperature=0.0, max_tokens=512
        )

        # Parse evaluation
        score = 0.0
        approved = False
        feedback = ""

        for line in response.split("\n"):
            line = line.strip()

            if line.startswith("SCORE:"):
                try:
                    score_part = line.split(":")[1].strip()
                    score = float(score_part.split()[0])
                except:
                    score = 0.0

            elif line.startswith("FEEDBACK:"):
                feedback = line.replace("FEEDBACK:", "").strip()

        # Auto-approve if score meets threshold
        if score >= self.threshold:
            approved = True

        return approved, score, feedback or response[:200]


def main():
    """Run Clarifier-Loop example."""

    criteria = {
        "Clarity": "Clear and easy to understand",
        "Completeness": "Covers all key points",
        "Structure": "Well-organized with sections",
        "Conciseness": "No unnecessary verbosity",
    }

    task = """Write a brief explanation of what
recursion is in programming, suitable for
beginners."""

    print("=" * 70)
    print("CLARIFIER-LOOP EXAMPLE")
    print("=" * 70)
    print(f"\nTask: {task}\n")

    loop = ClarifierLoop(
        quality_criteria=criteria,
        approval_threshold=8.0,
        max_iterations=3,
    )

    result = loop.generate_and_refine(task)

    print("\n" + "=" * 70)
    print("FINAL RESULT")
    print("=" * 70)
    print(f"Approved: {result['approved']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Final Score: {result['final_score']:.1f}/10")

    print("\n" + "=" * 70)
    print("FINAL OUTPUT")
    print("=" * 70)
    print(result["final_output"])


if __name__ == "__main__":
    main()
```

**Expected Output:**
```
======================================================================
CLARIFIER-LOOP EXAMPLE
======================================================================

Task: Write a brief explanation of what recursion is in programming...

Starting Clarifier-Loop (max 3 iterations)
======================================================================

--- Iteration 1 ---
Generating initial draft...
Evaluating draft...

Score: 6.5/10
Approved: False
Feedback: Add examples and improve structure

--- Iteration 2 ---
Revising based on feedback...
Evaluating draft...

Score: 8.5/10
Approved: True

======================================================================
FINAL RESULT
======================================================================
Approved: True
Iterations: 2
Final Score: 8.5/10
```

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

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
