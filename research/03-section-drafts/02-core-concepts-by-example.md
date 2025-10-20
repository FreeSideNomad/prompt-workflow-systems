# Section 2: Core Concepts by Example

## Introduction

The best way to understand prompt-driven agent workflows is to build one, step by step. This section takes you from the simplest possible LLM interaction to a sophisticated multi-agent system, introducing core concepts through working examples.

We'll build three increasingly complex systems:
1. **Single Prompt:** A simple task with one LLM call
2. **Prompt Loop:** Adding iteration and state management
3. **Multi-Component Agent:** Planner-Executor-Critic pattern

By the end, you'll understand the fundamental building blocks that underlie all agent workflows.

---

## Example 1: The Minimal Single-Prompt Task

Let's start with the simplest possible task: **summarize a research paper**.

### Naive Implementation

```python
import anthropic

client = anthropic.Anthropic(api_key="your-key")

def summarize_paper(paper_text: str) -> str:
    """Summarize a research paper in one LLM call."""

    prompt = f"""Summarize this research paper in 2-3 paragraphs:

{paper_text}

Summary:"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text

# Usage
paper = open("paper.txt").read()
summary = summarize_paper(paper)
print(summary)
```

This works for short papers, but has limitations:

**Problems:**
- **Context limits:** Long papers won't fit in context window
- **No control over quality:** Cannot specify summary structure
- **No verification:** Cannot check if summary is accurate
- **No improvement:** One-shot, no opportunity to refine

### Improved: Adding Structure

We can improve reliability by adding structure to the prompt:

```python
def summarize_paper_structured(paper_text: str) -> str:
    """Summarize with explicit structure."""

    prompt = f"""Summarize this research paper using the following structure:

1. **Main contribution** (1 sentence)
2. **Methodology** (2-3 sentences)
3. **Key findings** (2-3 sentences)
4. **Limitations** (1-2 sentences)

Paper:
{paper_text}

Structured summary:"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        temperature=0.3,  # Lower temperature for more focused output
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text
```

**Key improvements:**
- **Explicit structure:** Ensures coverage of important aspects
- **Temperature control:** Lower temperature (0.3) for deterministic output
- **Clear expectations:** Model knows exactly what to produce

**When single prompts work:**
- Task is well-defined and bounded
- Input fits comfortably in context
- Output quality is acceptable without refinement
- No need for external tools or data

**When to move beyond:**
- Task requires multiple steps
- Need to verify or refine output
- Input too large for single context
- Need to maintain state across interactions

---

## Example 2: From Prompt to Loop to State Machine

Many tasks benefit from **iteration**—generating output, evaluating it, and refining. Let's build a summary refiner that improves its output through feedback.

### The Basic Loop

```python
def summarize_with_refinement(paper_text: str, iterations: int = 2) -> str:
    """Summarize, then refine based on self-critique."""

    # Initial summary
    summary = summarize_paper_structured(paper_text)

    # Refinement loop
    for i in range(iterations):
        # Critique current summary
        critique = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            messages=[{
                "role": "user",
                "content": f"""Critique this summary of a research paper:

Summary: {summary}

What's missing or unclear? Be specific."""
            }]
        ).content[0].text

        # Refine based on critique
        summary = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{
                "role": "user",
                "content": f"""Improve this summary based on the critique:

Original summary: {summary}

Critique: {critique}

Improved summary:"""
            }]
        ).content[0].text

        print(f"Iteration {i+1} complete")

    return summary
```

**This introduces several key concepts:**

1. **State:** `summary` carries forward across iterations
2. **Iteration:** Loop continues until fixed number of refinements
3. **Self-critique:** Model evaluates its own output
4. **Progressive refinement:** Each iteration improves quality

### Adding Termination Conditions

Fixed iterations are crude. Better: **stop when quality is sufficient**.

```python
def summarize_until_good(paper_text: str, max_iterations: int = 5) -> str:
    """Refine until summary meets quality criteria."""

    summary = summarize_paper_structured(paper_text)

    for i in range(max_iterations):
        # Evaluate quality (score 1-10)
        evaluation = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=100,
            messages=[{
                "role": "user",
                "content": f"""Rate this research paper summary on quality (1-10):

Summary: {summary}

Consider: accuracy, completeness, clarity, conciseness.

Score (just the number):"""
            }]
        ).content[0].text.strip()

        score = int(evaluation)
        print(f"Iteration {i+1}: Quality score = {score}")

        # Termination condition
        if score >= 8:
            print("Quality threshold met!")
            break

        # Otherwise, refine
        critique = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            messages=[{
                "role": "user",
                "content": f"""This summary scored {score}/10. What needs improvement?

Summary: {summary}

Specific improvements needed:"""
            }]
        ).content[0].text

        summary = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{
                "role": "user",
                "content": f"""Improve this summary:

{summary}

Improvements needed: {critique}

Improved summary:"""
            }]
        ).content[0].text

    return summary
```

**Now we have a state machine:**

```
[Generate Summary] → [Evaluate Quality] → Score < 8? → [Critique] → [Refine] → [Evaluate Quality]
                           ↓
                       Score >= 8
                           ↓
                       [Return]
```

**Key concepts:**
- **Termination conditions:** Stop when quality threshold met OR max iterations reached
- **Adaptive behavior:** Response depends on evaluation score
- **State transitions:** Clear progression through states

### Tracking State Explicitly

For complex workflows, explicit state management helps:

```python
from typing import TypedDict, List

class SummaryState(TypedDict):
    paper_text: str
    summary: str
    critiques: List[str]
    scores: List[int]
    iteration: int

def summarize_with_state(paper_text: str) -> SummaryState:
    """Summarize with explicit state tracking."""

    state: SummaryState = {
        "paper_text": paper_text,
        "summary": "",
        "critiques": [],
        "scores": [],
        "iteration": 0
    }

    # Initial summary
    state["summary"] = summarize_paper_structured(state["paper_text"])

    while state["iteration"] < 5:
        state["iteration"] += 1

        # Evaluate
        score = evaluate_summary(state["summary"])
        state["scores"].append(score)

        if score >= 8:
            break

        # Critique and refine
        critique = critique_summary(state["summary"], score)
        state["critiques"].append(critique)

        state["summary"] = refine_summary(state["summary"], critique)

    return state

# Now we can inspect the full history
result = summarize_with_state(paper)
print(f"Final summary after {result['iteration']} iterations")
print(f"Score progression: {result['scores']}")
print(f"Final score: {result['scores'][-1]}")
```

**Benefits of explicit state:**
- **Debuggability:** Inspect state at any point
- **Observability:** Track progression over time
- **Reproducibility:** State captures full execution history
- **Testability:** Easy to verify state transitions

---

## Example 3: First Multi-Agent System (Planner-Executor-Critic)

Now let's build a true multi-agent system using the **Planner-Executor-Critic (PEC)** pattern. This demonstrates how multiple specialized agents collaborate on complex tasks.

### The Problem

**Task:** Create a comprehensive research report on a technical topic.

**Challenges:**
- Too complex for single prompt (planning, research, writing)
- Requires structured approach (outline before content)
- Needs quality control (verification and refinement)

### The Solution: Three Specialized Agents

```python
class PlannerAgent:
    """Creates structured plans for complex tasks."""

    def __init__(self, client):
        self.client = client

    def plan(self, goal: str) -> str:
        """Create a structured plan to achieve goal."""

        prompt = f"""You are a strategic planner. Create a detailed plan for this goal:

Goal: {goal}

Create a step-by-step plan with:
1. Research questions to answer
2. Outline structure (sections and subsections)
3. Key points to cover in each section

Plan:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text


class ExecutorAgent:
    """Executes plans by generating content."""

    def __init__(self, client):
        self.client = client

    def execute(self, plan: str, step: str) -> str:
        """Execute a specific step from the plan."""

        prompt = f"""You are a research writer. Execute this step from the plan:

Overall plan:
{plan}

Current step to execute:
{step}

Write comprehensive, accurate content for this step:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text


class CriticAgent:
    """Evaluates outputs and suggests improvements."""

    def __init__(self, client):
        self.client = client

    def critique(self, plan: str, output: str) -> dict:
        """Evaluate output against plan."""

        prompt = f"""You are a critical reviewer. Evaluate this output:

Plan: {plan}

Output: {output}

Provide:
1. Quality score (1-10)
2. What's done well
3. What needs improvement
4. Specific actionable feedback

Format as:
SCORE: [number]
STRENGTHS: [list]
WEAKNESSES: [list]
FEEDBACK: [specific improvements]"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse response (simplified)
        text = response.content[0].text
        score = int(text.split("SCORE:")[1].split("\n")[0].strip())

        return {
            "score": score,
            "full_critique": text
        }
```

### Orchestrating the Agents

```python
class PECOrchestrator:
    """Orchestrates Planner-Executor-Critic workflow."""

    def __init__(self, api_key: str):
        client = anthropic.Anthropic(api_key=api_key)
        self.planner = PlannerAgent(client)
        self.executor = ExecutorAgent(client)
        self.critic = CriticAgent(client)

    def create_report(self, topic: str) -> str:
        """Create research report using PEC pattern."""

        print("📋 Planning...")
        plan = self.planner.plan(f"Create a research report on: {topic}")
        print(f"Plan created: {len(plan)} chars\n")

        print("✍️  Executing...")
        draft = self.executor.execute(plan, "Write the full report based on this plan")
        print(f"Draft created: {len(draft)} chars\n")

        # Critique-refine loop
        for i in range(3):
            print(f"🔍 Critique iteration {i+1}...")
            critique = self.critic.critique(plan, draft)

            print(f"Score: {critique['score']}/10")

            if critique['score'] >= 8:
                print("✅ Quality threshold met!")
                break

            print("🔧 Refining based on feedback...")
            draft = self.executor.execute(
                plan,
                f"Revise the report based on this feedback:\n{critique['full_critique']}"
            )

        return draft


# Usage
orchestrator = PECOrchestrator(api_key="your-key")
report = orchestrator.create_report("Retrieval-Augmented Generation in LLMs")
print("\n" + "="*50)
print("FINAL REPORT")
print("="*50)
print(report)
```

### What We've Built

This multi-agent system demonstrates:

**1. Role Specialization:**
- Planner: Strategic thinking
- Executor: Content generation
- Critic: Quality evaluation

**2. Clear Interfaces:**
- Each agent has well-defined inputs/outputs
- Agents are reusable across different tasks

**3. Orchestration Logic:**
- Orchestrator coordinates agent interactions
- Manages workflow state
- Implements control flow (loops, conditions)

**4. Iterative Improvement:**
- Critique-refine loop improves quality
- Termination conditions prevent infinite loops

**5. Separation of Concerns:**
- Planning separated from execution
- Execution separated from evaluation
- Each component independently testable

---

## Key Concepts Summary

### From Single Prompt to Workflow

| Concept | Single Prompt | Loop | Multi-Agent |
|---------|---------------|------|-------------|
| **Components** | 1 LLM call | Multiple calls | Multiple specialized agents |
| **State** | None | Accumulated in variables | Explicit state object |
| **Control Flow** | Linear | Iterative with conditions | Orchestrated graph |
| **Reusability** | Low | Medium | High (agents reusable) |
| **Debuggability** | Limited | Better (inspect per iteration) | Best (inspect per agent) |

### When to Use Each Approach

**Single Prompt:**
- Task is simple and well-defined
- No need for refinement
- Output quality acceptable in one shot

**Prompt Loop:**
- Task benefits from iteration
- Quality improves with refinement
- Need to verify outputs

**Multi-Agent Workflow:**
- Complex task with multiple concerns
- Different steps require different expertise
- Need modularity and reusability
- Want to compose agents into larger systems

---

## Patterns Introduced

This section introduced three foundational patterns:

### 1. Chain-of-Thought (Implicit)
Our structured prompts encouraged step-by-step reasoning by explicitly requesting components (contribution, methodology, findings, limitations).

**Reference:** See Pattern 01-chain-of-thought.md

### 2. Reflexion (Critique-Refine Loop)
The summary refiner and PEC orchestrator both implement reflexion: evaluate output, generate critique, refine based on feedback.

**Reference:** See Pattern 06-reflexion.md

### 3. Planner-Executor-Critic
Our three-agent system directly implements this pattern, separating planning, execution, and evaluation into specialized roles.

**Reference:** See Pattern 04-planner-executor-critic.md

---

## Practical Takeaways

**1. Start Simple, Add Complexity Gradually**
Begin with single prompts. Add loops when needed. Introduce multiple agents only when complexity justifies it.

**2. Make State Explicit**
Tracking state in typed dictionaries makes workflows easier to debug, test, and reason about.

**3. Use Termination Conditions**
Always bound loops with both quality thresholds AND max iterations to prevent runaway execution.

**4. Specialize Agents by Role**
Each agent should have one clear responsibility. Avoid "god agents" that try to do everything.

**5. Design for Observability**
Print progress, log scores, track iterations. Workflows are easier to improve when you can see what's happening.

---

## Next Steps

You now understand the core concepts:
- Single prompts vs. workflows
- State management and iteration
- Multi-agent collaboration
- Role specialization

In **Section 3: Building Blocks**, we'll decompose these concepts further, exploring:
- How to define reusable roles
- YAML/Markdown prompt packs (Anthropic Skills pattern)
- Input/output contracts
- Handling ambiguity

Then in **Section 4: Patterns and Architectures**, we'll explore 15 battle-tested patterns that extend these foundations.

---

## Exercises

**Exercise 1: Extend the Refiner**
Modify `summarize_until_good` to track not just scores but specific quality dimensions (accuracy, clarity, completeness). Refine only the dimensions that score < 8.

**Exercise 2: Add a Fourth Agent**
Add a `ResearcherAgent` to the PEC system that gathers information before the Executor writes. The workflow becomes: Plan → Research → Execute → Critique → Refine.

**Exercise 3: Implement Parallel Execution**
Modify the PEC orchestrator to generate multiple drafts in parallel (with different temperatures/prompts), have the Critic score all of them, and select the best.

---

## References

1. Anthropic. *Building Effective Agents.* https://www.anthropic.com/research/building-effective-agents
2. Shinn, N., et al. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning.* ArXiv 2303.11366.
3. LangChain. *Agent Architectures.* https://python.langchain.com/docs/modules/agents/

---

*Section draft: 2025-10-19*
*Word count: ~2,800 words*
*Status: Ready for integration*
