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
import os
from typing import Optional


def summarize_paper(paper_text: str,
                   api_key: Optional[str] = None) -> str:
    """
    Summarize a research paper in one LLM call.

    This is the simplest possible approach - one prompt, one response.
    Works well for short papers but has limitations for complex content.

    Args:
        paper_text: The full text of the research paper
        api_key: Anthropic API key (uses env var if not provided)

    Returns:
        A 2-3 paragraph summary of the paper

    Limitations:
        - Context window limits for long papers
        - No control over summary structure
        - No verification of accuracy
        - No refinement opportunity
    """
    # Initialize Anthropic client
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)

    # Construct the prompt
    prompt = f"""Summarize this research paper in 2-3 paragraphs:

{paper_text}

Summary:"""

    # Make the API call
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    # Extract text from response
    return response.content[0].text


def main():
    """Example usage of single-prompt summarization."""

    # Sample research paper excerpt (abbreviated for example)
    sample_paper = """
    Title: Attention Is All You Need

    Abstract: The dominant sequence transduction models are based on
    complex recurrent or convolutional neural networks. We propose a
    new simple network architecture, the Transformer, based solely on
    attention mechanisms, dispensing with recurrence and convolutions
    entirely...

    [Full paper text would go here]
    """

    print("="*60)
    print("SINGLE-PROMPT PAPER SUMMARIZATION")
    print("="*60)

    # Generate summary
    summary = summarize_paper(sample_paper)

    print("\nSUMMARY:")
    print("-"*60)
    print(summary)

    # This works but gives us no control over:
    # 1. What aspects are covered
    # 2. How accurate the summary is
    # 3. Whether key details are missed
    # 4. How to improve if quality is low


if __name__ == "__main__":
    main()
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
import anthropic
import os
from typing import Dict, Optional


def summarize_paper_structured(paper_text: str,
                               api_key: Optional[str] = None) -> str:
    """
    Summarize with explicit structure and requirements.

    By specifying exactly what we want, we get more consistent
    and comprehensive summaries. This is a key principle in
    prompt engineering: be explicit about structure.

    Args:
        paper_text: The full text of the research paper
        api_key: Anthropic API key (uses env var if not provided)

    Returns:
        A structured summary covering key aspects

    Improvements over naive version:
        - Explicit structure ensures coverage
        - Lower temperature for consistency
        - Clear section requirements
    """
    # Initialize client
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)

    # Structured prompt with explicit requirements
    prompt = f"""Summarize this research paper using the following structure:

1. **Main contribution** (1 sentence)
   - What is the key innovation or finding?

2. **Methodology** (2-3 sentences)
   - What approach did the authors take?
   - What data or experiments were used?

3. **Key findings** (2-3 sentences)
   - What were the main results?
   - How do they compare to prior work?

4. **Limitations** (1-2 sentences)
   - What are the acknowledged weaknesses?
   - What future work is needed?

Paper:
{paper_text}

Structured summary:"""

    # Make API call with lower temperature for focused output
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        temperature=0.3,  # Lower temperature = more deterministic
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text


def main():
    """Example demonstrating structured summarization."""

    sample_paper = """
    Title: Attention Is All You Need

    Abstract: The dominant sequence transduction models are based on
    complex recurrent or convolutional neural networks. We propose a
    new simple network architecture, the Transformer, based solely on
    attention mechanisms...

    Introduction: Recurrent neural networks have been the standard
    approach for sequence modeling. However, they have limitations in
    parallelization...

    [Full paper content]
    """

    print("="*60)
    print("STRUCTURED PAPER SUMMARIZATION")
    print("="*60)

    summary = summarize_paper_structured(sample_paper)

    print("\nSTRUCTURED SUMMARY:")
    print("-"*60)
    print(summary)

    # Benefits of structured approach:
    # ✓ Ensures all important aspects covered
    # ✓ More consistent output format
    # ✓ Easier to parse programmatically
    # ✓ Better user experience (predictable structure)


if __name__ == "__main__":
    main()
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
import anthropic
import os
from typing import Optional


def summarize_with_refinement(paper_text: str,
                              iterations: int = 2,
                              api_key: Optional[str] = None) -> str:
    """
    Summarize, then refine based on self-critique.

    This introduces iteration: we generate an initial summary,
    then ask the model to critique and improve it multiple times.

    Args:
        paper_text: The research paper to summarize
        iterations: Number of refinement iterations
        api_key: Anthropic API key

    Returns:
        The refined summary after multiple improvement cycles
    """
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)

    # Step 1: Generate initial summary
    initial_prompt = f"""Summarize this research paper in 2-3 paragraphs:

{paper_text}

Focus on main contributions, methodology, and key findings."""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        temperature=0.3,
        messages=[{"role": "user", "content": initial_prompt}]
    )

    summary = response.content[0].text
    print(f"Initial summary generated ({len(summary)} chars)")

    # Step 2: Iterative refinement loop
    for i in range(iterations):
        print(f"\nRefinement iteration {i+1}/{iterations}")

        # Critique current summary
        critique_prompt = f"""Review this summary of a research paper:

{summary}

What's missing or unclear? Be specific about:
1. Technical accuracy
2. Completeness of key points
3. Clarity of explanation"""

        critique_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            temperature=0.3,
            messages=[{"role": "user", "content": critique_prompt}]
        )

        critique = critique_response.content[0].text
        print(f"Critique: {critique[:100]}...")

        # Refine based on critique
        refine_prompt = f"""Improve this summary based on the critique:

Original summary:
{summary}

Critique:
{critique}

Provide an improved summary addressing these issues:"""

        refine_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            temperature=0.3,
            messages=[{"role": "user", "content": refine_prompt}]
        )

        summary = refine_response.content[0].text
        print(f"Refined summary generated ({len(summary)} chars)")

    return summary


def main():
    """Demonstrate iterative refinement."""
    sample_paper = """
    Title: Attention Is All You Need

    Abstract: The dominant sequence transduction models are based on
    complex recurrent or convolutional neural networks...

    [Full paper text]
    """

    print("="*60)
    print("ITERATIVE REFINEMENT EXAMPLE")
    print("="*60)

    final_summary = summarize_with_refinement(
        paper_text=sample_paper,
        iterations=2
    )

    print("\n" + "="*60)
    print("FINAL SUMMARY")
    print("="*60)
    print(final_summary)


if __name__ == "__main__":
    main()
```

**This introduces several key concepts:**

1. **State:** `summary` carries forward across iterations
2. **Iteration:** Loop continues until fixed number of refinements
3. **Self-critique:** Model evaluates its own output
4. **Progressive refinement:** Each iteration improves quality

### Adding Termination Conditions

Fixed iterations are crude. Better: **stop when quality is sufficient**.

```python
import anthropic
import os
import re
from typing import Optional, Tuple


def evaluate_summary_quality(summary: str, paper_text: str,
                             client: anthropic.Anthropic) -> Tuple[int, str]:
    """
    Evaluate summary quality and return score with critique.

    Args:
        summary: The summary to evaluate
        paper_text: Original paper (for reference)
        client: Anthropic client

    Returns:
        Tuple of (score 1-10, specific critique)
    """
    eval_prompt = f"""Evaluate this research paper summary on a scale of 1-10:

Summary:
{summary}

Consider:
1. Accuracy (covers main points correctly)
2. Completeness (no critical omissions)
3. Clarity (easy to understand)
4. Conciseness (no unnecessary verbosity)

Respond in this format:
Score: [number 1-10]
Critique: [specific issues or improvements needed]"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=300,
        temperature=0.0,  # Deterministic for evaluation
        messages=[{"role": "user", "content": eval_prompt}]
    )

    eval_text = response.content[0].text

    # Extract score from response
    score_match = re.search(r'Score:\s*(\d+)', eval_text)
    score = int(score_match.group(1)) if score_match else 5

    # Extract critique
    critique_match = re.search(r'Critique:\s*(.+)', eval_text, re.DOTALL)
    critique = critique_match.group(1).strip() if critique_match else eval_text

    return score, critique


def summarize_until_good(paper_text: str,
                        max_iterations: int = 5,
                        target_score: int = 8,
                        api_key: Optional[str] = None) -> dict:
    """
    Refine until summary meets quality criteria.

    This implements adaptive termination: we stop when the summary
    is good enough (score >= target) OR we hit max iterations.

    Args:
        paper_text: The research paper to summarize
        max_iterations: Maximum refinement attempts
        target_score: Quality score threshold (1-10)
        api_key: Anthropic API key

    Returns:
        Dict with final summary, score, and iteration count
    """
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)

    # Generate initial summary
    initial_prompt = f"""Summarize this research paper in 2-3 paragraphs:

{paper_text}"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        temperature=0.3,
        messages=[{"role": "user", "content": initial_prompt}]
    )

    summary = response.content[0].text
    print(f"\nInitial summary generated")

    # Iterative refinement with quality-based termination
    for iteration in range(max_iterations):
        # Evaluate current quality
        score, critique = evaluate_summary_quality(
            summary, paper_text, client
        )

        print(f"\nIteration {iteration + 1}:")
        print(f"  Score: {score}/10")
        print(f"  Critique: {critique[:80]}...")

        # Check termination condition
        if score >= target_score:
            print(f"\n✓ Target score reached ({score}/10)!")
            return {
                'summary': summary,
                'score': score,
                'iterations': iteration + 1,
                'converged': True
            }

        # Refine based on critique
        refine_prompt = f"""Improve this summary based on feedback:

Current summary:
{summary}

Feedback (Score: {score}/10):
{critique}

Provide an improved version addressing these issues:"""

        refine_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            temperature=0.3,
            messages=[{"role": "user", "content": refine_prompt}]
        )

        summary = refine_response.content[0].text

    # Max iterations reached without meeting target
    final_score, _ = evaluate_summary_quality(
        summary, paper_text, client
    )

    print(f"\nMax iterations reached. Final score: {final_score}/10")

    return {
        'summary': summary,
        'score': final_score,
        'iterations': max_iterations,
        'converged': False
    }


def main():
    """Demonstrate quality-based termination."""
    sample_paper = """
    Title: Attention Is All You Need

    Abstract: The dominant sequence transduction models...
    [Full paper text]
    """

    print("="*60)
    print("QUALITY-BASED REFINEMENT")
    print("="*60)

    result = summarize_until_good(
        paper_text=sample_paper,
        max_iterations=5,
        target_score=8
    )

    print("\n" + "="*60)
    print(f"FINAL RESULT (Score: {result['score']}/10)")
    print("="*60)
    print(result['summary'])
    print(f"\nConverged: {result['converged']}")
    print(f"Iterations: {result['iterations']}")


if __name__ == "__main__":
    main()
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
import anthropic
import os
from typing import TypedDict, List, Optional
from datetime import datetime


class SummaryState(TypedDict):
    """Explicit state for summary refinement workflow."""
    paper_text: str
    current_summary: str
    iteration: int
    scores: List[int]
    critiques: List[str]
    converged: bool
    final_score: int
    start_time: str
    end_time: Optional[str]


def summarize_with_state(paper_text: str,
                        max_iterations: int = 5,
                        target_score: int = 8,
                        api_key: Optional[str] = None) -> SummaryState:
    """
    Summarize with explicit state tracking.

    This version maintains a complete state object that captures
    the entire workflow execution history. Useful for debugging,
    testing, and observability.

    Args:
        paper_text: The research paper to summarize
        max_iterations: Maximum refinement iterations
        target_score: Quality threshold
        api_key: Anthropic API key

    Returns:
        Complete state object with execution history
    """
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)

    # Initialize state
    state: SummaryState = {
        'paper_text': paper_text,
        'current_summary': '',
        'iteration': 0,
        'scores': [],
        'critiques': [],
        'converged': False,
        'final_score': 0,
        'start_time': datetime.now().isoformat(),
        'end_time': None
    }

    # Generate initial summary
    initial_prompt = f"""Summarize this research paper:

{paper_text}"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        temperature=0.3,
        messages=[{"role": "user", "content": initial_prompt}]
    )

    state['current_summary'] = response.content[0].text
    print(f"Initial summary: {len(state['current_summary'])} chars")

    # Refinement loop with state tracking
    for i in range(max_iterations):
        state['iteration'] = i + 1

        # Evaluate quality
        eval_prompt = f"""Rate this summary 1-10:

{state['current_summary']}

Format: Score: [number]
Critique: [feedback]"""

        eval_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            temperature=0.0,
            messages=[{"role": "user", "content": eval_prompt}]
        )

        eval_text = eval_response.content[0].text

        # Parse score and critique
        import re
        score_match = re.search(r'Score:\s*(\d+)', eval_text)
        score = int(score_match.group(1)) if score_match else 5

        critique_match = re.search(r'Critique:\s*(.+)', eval_text,
                                  re.DOTALL)
        critique = (critique_match.group(1).strip()
                   if critique_match else eval_text)

        # Update state
        state['scores'].append(score)
        state['critiques'].append(critique)

        print(f"\nIteration {i+1}: Score = {score}/10")

        # Check termination
        if score >= target_score:
            state['converged'] = True
            state['final_score'] = score
            break

        # Refine based on critique
        refine_prompt = f"""Improve this summary:

{state['current_summary']}

Issues: {critique}

Improved version:"""

        refine_response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            temperature=0.3,
            messages=[{"role": "user", "content": refine_prompt}]
        )

        state['current_summary'] = refine_response.content[0].text

    # Finalize state
    if not state['converged']:
        state['final_score'] = state['scores'][-1] if state['scores'] else 0

    state['end_time'] = datetime.now().isoformat()

    return state


def print_state_summary(state: SummaryState):
    """Pretty print state for debugging."""
    print("\n" + "="*60)
    print("WORKFLOW STATE SUMMARY")
    print("="*60)
    print(f"Iterations: {state['iteration']}")
    print(f"Converged: {state['converged']}")
    print(f"Final Score: {state['final_score']}/10")
    print(f"Score Progression: {' → '.join(map(str, state['scores']))}")
    print(f"Duration: {state['start_time']} to {state['end_time']}")
    print("\nFinal Summary:")
    print("-"*60)
    print(state['current_summary'])


def main():
    """Demonstrate explicit state tracking."""
    sample_paper = """
    Title: Attention Is All You Need
    [Full paper text...]
    """

    state = summarize_with_state(
        paper_text=sample_paper,
        max_iterations=3,
        target_score=8
    )

    print_state_summary(state)


if __name__ == "__main__":
    main()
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
import anthropic
import os
from typing import Dict, Any


class PlannerAgent:
    """
    Creates structured plans for complex tasks.

    The Planner specializes in strategic thinking and decomposition.
    It breaks down high-level goals into actionable steps.
    """

    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def plan(self, goal: str) -> str:
        """
        Create a detailed plan to achieve the goal.

        Args:
            goal: High-level objective to achieve

        Returns:
            Step-by-step plan as a string
        """
        system_prompt = """You are an expert strategic planner.
Given a goal, create a clear, actionable plan with numbered steps.
Be specific about what needs to be done at each stage."""

        prompt = f"""Create a detailed plan for this goal:

{goal}

Provide:
1. Overview (1 sentence)
2. Key steps (numbered list, 4-6 steps)
3. Success criteria (how to know when done)

Plan:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1000,
            temperature=0.3,  # Lower temp for focused planning
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text


class ExecutorAgent:
    """
    Executes plans and generates content.

    The Executor specializes in implementation and production.
    It takes plans and produces concrete outputs.
    """

    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def execute(self, plan: str, context: str = "") -> str:
        """
        Execute a plan to produce output.

        Args:
            plan: The plan to follow
            context: Additional context or previous feedback

        Returns:
            Generated output
        """
        system_prompt = """You are an expert executor.
Follow plans carefully and produce high-quality outputs.
Be thorough and detail-oriented."""

        prompt = f"""Execute this plan:

{plan}

{f'Additional context: {context}' if context else ''}

Produce the complete output as specified in the plan:"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2048,
            temperature=0.5,  # Higher temp for creative content
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text


class CriticAgent:
    """
    Evaluates outputs and provides constructive feedback.

    The Critic specializes in quality assessment and improvement
    suggestions. It identifies weaknesses and rates outputs.
    """

    def __init__(self, client: anthropic.Anthropic):
        self.client = client

    def critique(self, plan: str, output: str) -> Dict[str, Any]:
        """
        Evaluate output against plan and provide feedback.

        Args:
            plan: The original plan
            output: The execution result to evaluate

        Returns:
            Dict with score, strengths, weaknesses, suggestions
        """
        system_prompt = """You are an expert critic.
Evaluate outputs objectively and provide constructive feedback.
Be specific about both strengths and areas for improvement."""

        prompt = f"""Evaluate this output against the plan:

Plan:
{plan}

Output:
{output}

Provide evaluation in this format:
Score: [1-10]
Strengths: [bullet points]
Weaknesses: [bullet points]
Suggestions: [specific improvements]"""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            temperature=0.0,  # Deterministic for evaluation
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )

        critique_text = response.content[0].text

        # Parse critique (simplified parsing)
        import re
        score_match = re.search(r'Score:\s*(\d+)', critique_text)
        score = int(score_match.group(1)) if score_match else 5

        return {
            'score': score,
            'raw_critique': critique_text
        }


# Example usage of individual agents
if __name__ == "__main__":
    client = anthropic.Anthropic(
        api_key=os.environ.get("ANTHROPIC_API_KEY")
    )

    # Create agents
    planner = PlannerAgent(client)
    executor = ExecutorAgent(client)
    critic = CriticAgent(client)

    # Use agents independently
    goal = "Create a technical blog post about prompt patterns"

    plan = planner.plan(goal)
    print("PLAN:")
    print(plan)

    output = executor.execute(plan)
    print("\nOUTPUT:")
    print(output[:200] + "...")

    critique = critic.critique(plan, output)
    print(f"\nCRITIQUE: Score = {critique['score']}/10")
```

### Orchestrating the Agents

```python
import anthropic
import os
from typing import Dict, Any, Optional


class PECOrchestrator:
    """
    Orchestrates the Planner-Executor-Critic workflow.

    The orchestrator coordinates the three agents, manages state,
    and implements the control flow (sequential execution, loops,
    termination conditions).
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize orchestrator with all three agents.

        Args:
            api_key: Anthropic API key (uses env var if not provided)
        """
        if api_key is None:
            api_key = os.environ.get("ANTHROPIC_API_KEY")

        client = anthropic.Anthropic(api_key=api_key)

        # Initialize specialized agents
        self.planner = PlannerAgent(client)
        self.executor = ExecutorAgent(client)
        self.critic = CriticAgent(client)

    def create_report(self,
                     topic: str,
                     max_iterations: int = 3,
                     target_score: int = 8) -> Dict[str, Any]:
        """
        Create a research report using PEC workflow.

        Workflow:
        1. Planner creates structured plan
        2. Executor generates initial draft
        3. Loop:
           - Critic evaluates draft
           - If score >= target, done
           - Else, Executor refines based on critique
        4. Return final draft with metadata

        Args:
            topic: The research topic
            max_iterations: Max refinement iterations
            target_score: Quality threshold to stop

        Returns:
            Dict with report, plan, score, iterations
        """
        print("="*60)
        print(f"PEC WORKFLOW: {topic}")
        print("="*60)

        # Phase 1: Planning
        print("\n[1/3] PLANNING...")
        goal = f"Create a comprehensive research report on: {topic}"
        plan = self.planner.plan(goal)
        print(f"Plan created ({len(plan)} chars)")
        print(f"\nPlan preview:\n{plan[:200]}...\n")

        # Phase 2: Initial Execution
        print("[2/3] EXECUTING PLAN...")
        draft = self.executor.execute(
            plan=plan,
            context="This is the initial draft."
        )
        print(f"Draft created ({len(draft)} chars)")

        # Phase 3: Critique-Refine Loop
        print("\n[3/3] CRITIQUE & REFINEMENT LOOP...")

        for iteration in range(max_iterations):
            print(f"\n--- Iteration {iteration + 1}/{max_iterations} ---")

            # Evaluate current draft
            critique = self.critic.critique(plan, draft)
            score = critique['score']

            print(f"Score: {score}/10")
            print(f"Critique preview:\n{critique['raw_critique'][:150]}...")

            # Check termination condition
            if score >= target_score:
                print(f"\n✓ Target score reached ({score}/10)!")
                return {
                    'report': draft,
                    'plan': plan,
                    'final_score': score,
                    'iterations': iteration + 1,
                    'converged': True
                }

            # Refine based on critique
            print("\nRefining draft...")
            context = f"""Previous score: {score}/10

Feedback from critic:
{critique['raw_critique']}

Please address these issues in the revised version."""

            draft = self.executor.execute(
                plan=plan,
                context=context
            )
            print(f"Revised draft created ({len(draft)} chars)")

        # Max iterations reached
        final_critique = self.critic.critique(plan, draft)
        final_score = final_critique['score']

        print(f"\nMax iterations reached. Final score: {final_score}/10")

        return {
            'report': draft,
            'plan': plan,
            'final_score': final_score,
            'iterations': max_iterations,
            'converged': False
        }


def main():
    """Demonstrate full PEC orchestration."""

    # Initialize orchestrator
    orchestrator = PECOrchestrator()

    # Create a research report
    result = orchestrator.create_report(
        topic="Retrieval-Augmented Generation (RAG) in Large Language Models",
        max_iterations=3,
        target_score=8
    )

    # Display results
    print("\n" + "="*60)
    print("FINAL REPORT")
    print("="*60)
    print(result['report'])

    print("\n" + "="*60)
    print("WORKFLOW METADATA")
    print("="*60)
    print(f"Final Score: {result['final_score']}/10")
    print(f"Iterations: {result['iterations']}")
    print(f"Converged: {result['converged']}")

    # The PEC pattern demonstrates:
    # ✓ Role specialization (planning, execution, evaluation)
    # ✓ Clear interfaces between components
    # ✓ Iterative improvement through feedback
    # ✓ Separation of concerns
    # ✓ Reusable agents


if __name__ == "__main__":
    main()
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
