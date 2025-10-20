# Reflexion Pattern

## Pattern Name and Classification

**Name:** Reflexion
**Classification:** Learning and Adaptation Pattern
**Category:** Behavioral Pattern

---

## Intent

Enable language model agents to learn from experience by adding an explicit reflection phase after task execution, allowing the agent to critique its own performance, identify mistakes, and improve strategies over successive attempts without parameter updates.

---

## Also Known As

- Self-Reflection Pattern
- Learn-from-Mistakes Pattern
- Metacognitive Agent Pattern
- Iterative Improvement Pattern

---

## Motivation

### Problem Scenario

You're building a code debugging agent. It attempts to fix a bug:

**Attempt 1 (using ReAct):**
```
Thought: The error says "index out of range". I should check array bounds.
Action: Add bounds checking
Observation: Still failing - different error now
Thought: Try another approach...
Action: Modify loop condition
Observation: Still broken
```

**Problem:** The agent keeps trying random fixes without learning from failures. It doesn't:
- Analyze WHY previous attempts failed
- Remember what didn't work
- Adjust its strategy based on failures
- Build on partial progress

### Solution

Add explicit reflection after each attempt:

```
┌─────────────────────────────────────┐
│  ATTEMPT 1                          │
│  Thought → Action → Observation     │
│  Result: Failed                     │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│  REFLECTION                         │
│  "My approach of adding bounds      │
│   checking didn't work because I    │
│   didn't check the loop logic.      │
│   Next time: analyze loop first."   │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│  ATTEMPT 2 (with learned insights)  │
│  Thought: Based on reflection,      │
│  I'll check the loop logic first    │
│  Action: Fix loop condition         │
│  Result: Success! ✓                 │
└─────────────────────────────────────┘
```

By explicitly reflecting on failures, the agent learns and improves across attempts.

---

## Applicability

Use Reflexion when:

- **Learning from failures is valuable:** Task benefits from iterative refinement
- **Multiple attempts available:** Can retry with improved strategy
- **Clear success criteria:** Can evaluate if attempt succeeded
- **Mistakes are instructive:** Failures reveal useful information
- **Complex problem-solving:** Simple trial-and-error insufficient
- **Long-term improvement needed:** Agent handles similar tasks repeatedly

Do NOT use when:
- **One-shot tasks:** No opportunity to retry
- **Cannot evaluate success:** No clear pass/fail criterion
- **Extremely simple tasks:** Reflection overhead not worthwhile
- **Perfect first-try expected:** Mistakes are unacceptable
- **No patterns in failures:** Each failure is completely unique

---

## Structure

### Process Architecture

```
              Task
                │
                ↓
┌────────────────────────────────────┐
│    Trial Attempt (ReAct-style)     │
│    Thought → Action → Observation  │
└────────────────────────────────────┘
                │
                ↓
┌────────────────────────────────────┐
│      Evaluate Attempt              │
│      Success? / Failure?           │
└────────────────────────────────────┘
                │
         ┌──────┴──────┐
         │             │
     Success       Failure
         │             │
         ↓             ↓
      Done    ┌──────────────────┐
              │   REFLECTION     │
              │   - What failed? │
              │   - Why?         │
              │   - Insights?    │
              │   - New strategy │
              └──────────────────┘
                      │
                      ↓
              [Store Reflection]
                      │
                      ↓
              ┌──────────────┐
              │  Next Attempt│
              │  (with memory)
              └──────────────┘
                      │
                      ↓
              [Repeat until success
               or max attempts]
```

### State Diagram

```
        ┌─────┐
  Start │ Idle│
        └──┬──┘
           │
           ↓
      ┌────────┐
      │ Acting │◄────────┐
      └───┬────┘         │
          │              │
          ↓              │
    ┌──────────┐    ┌────────────┐
    │Evaluating│───>│Reflecting  │
    └─────┬────┘    └─────┬──────┘
          │               │
       Success         Failure
          │               │
          ↓               │
       ┌─────┐            │
       │ Done│            │
       └─────┘            └──────┘
```

---

## Participants

### 1. Reflexion Agent
**Responsibilities:**
- Orchestrates attempt-reflect-retry loop
- Manages reflection memory
- Decides when to retry
- Tracks attempt history

### 2. Actor (ReAct-style Agent)
**Responsibilities:**
- Executes task attempt
- Generates thoughts and actions
- Uses tools as needed
- Produces attempt output

### 3. Evaluator
**Responsibilities:**
- Assesses attempt success/failure
- Provides feedback on what went wrong
- May use tests, metrics, or heuristics

### 4. Reflector (LLM)
**Responsibilities:**
- Analyzes failure reasons
- Identifies mistakes and patterns
- Generates strategic insights
- Suggests improvements for next attempt

### 5. Reflection Memory
**Responsibilities:**
- Stores reflections from past attempts
- Provides historical context
- Enables learning across attempts

---

## Collaborations

### Interaction Sequence

1. **User** submits task to **Reflexion Agent**
2. **Agent** invokes **Actor** for attempt
3. **Actor** tries to complete task (ReAct-style)
4. **Actor** produces output/trajectory
5. **Agent** invokes **Evaluator** on output
6. **If success:** Return result to **User**
7. **If failure:**
   - **Agent** invokes **Reflector** with failure info
   - **Reflector** analyzes and generates reflection
   - **Agent** stores reflection in **Memory**
   - **Agent** starts next attempt with reflection as context
8. **Repeat** until success or max attempts

### Sequence Diagram

```
User  Agent  Actor  Evaluator  Reflector  Memory
 |      |      |        |          |         |
 |--task─>|      |        |          |         |
 |      |──try─>|        |          |         |
 |      |      |        |          |         |
 |      |<─output|        |          |         |
 |      |──eval────────>|          |         |
 |      |<──fail────────|          |         |
 |      |                          |         |
 |      |──reflect───────────────>|         |
 |      |<──insights──────────────|         |
 |      |──store───────────────────────────>|
 |      |                          |         |
 |      |──try2─>|        |          |         |
 |      |  (with |        |          |         |
 |      | memory)|        |          |         |
 |      |<─output|        |          |         |
 |      |──eval────────>|          |         |
 |      |<──success────|          |         |
 |<─result|      |        |          |         |
```

---

## Consequences

### Benefits

1. **Learns Without Retraining:**
   - Improves through reflection, not gradient updates
   - No need for fine-tuning
   - Adapts in real-time

2. **Continuous Improvement:**
   - Each failure makes agent smarter
   - Builds knowledge across attempts
   - Avoids repeating mistakes

3. **Transparent Learning:**
   - Reflections are human-readable
   - Can inspect what agent learned
   - Explainable improvement process

4. **Systematic Error Correction:**
   - Analyzes root causes
   - Develops better strategies
   - More principled than random retries

5. **Memory Accumulation:**
   - Builds library of insights
   - Can apply lessons to future tasks
   - Long-term knowledge building

### Drawbacks

1. **Increased Iterations:**
   - Requires multiple attempts (typically 3-5)
   - Higher latency than single-shot
   - More LLM calls

2. **Cost Multiplication:**
   - Each iteration costs tokens
   - Reflection adds overhead
   - Can be expensive for complex tasks

3. **Quality of Reflection:**
   - Poor reflection → no improvement
   - Agent may misidentify failure causes
   - Can generate unhelpful insights

4. **Diminishing Returns:**
   - First reflection helps most
   - Later iterations may not improve much
   - Need stopping criteria

5. **Memory Management:**
   - Reflections accumulate
   - Long context may degrade performance
   - Need summarization or pruning

---

## Implementation

### Core Reflexion Implementation

```python
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass
import anthropic

@dataclass
class Attempt:
    """Represents one task attempt."""
    trajectory: str  # Thought-action-observation sequence
    output: str
    success: bool
    feedback: str

@dataclass
class Reflection:
    """Represents a reflection on failure."""
    failure_analysis: str
    insights: List[str]
    new_strategy: str

class ReflexionAgent:
    """
    Implements Reflexion pattern: Act → Evaluate → Reflect → Retry
    """

    def __init__(
        self,
        api_key: str,
        evaluator: Callable[[str], tuple],  # (success: bool, feedback: str)
        max_attempts: int = 5,
        model: str = "claude-sonnet-4-5"
    ):
        """
        Args:
            api_key: Anthropic API key
            evaluator: Function to evaluate attempt success
            max_attempts: Maximum retry attempts
            model: Model name
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.evaluator = evaluator
        self.max_attempts = max_attempts
        self.model = model
        self.reflections: List[Reflection] = []

    def solve(self, task: str, verbose: bool = True) -> Dict:
        """
        Solve task using Reflexion.

        Returns:
            dict with 'success', 'output', 'attempts', 'reflections'
        """
        attempts: List[Attempt] = []

        for attempt_num in range(1, self.max_attempts + 1):
            if verbose:
                print(f"\n{'='*60}")
                print(f"ATTEMPT {attempt_num}/{self.max_attempts}")
                print('='*60)

            # Execute attempt
            trajectory, output = self._execute_attempt(
                task,
                attempt_num,
                verbose
            )

            # Evaluate
            success, feedback = self.evaluator(output)

            attempt = Attempt(
                trajectory=trajectory,
                output=output,
                success=success,
                feedback=feedback
            )
            attempts.append(attempt)

            if verbose:
                print(f"\nEvaluation: {'✓ Success' if success else '✗ Failure'}")
                print(f"Feedback: {feedback}")

            if success:
                return {
                    'success': True,
                    'output': output,
                    'attempts': len(attempts),
                    'reflections': self.reflections,
                    'attempt_history': attempts
                }

            # Reflect on failure
            if attempt_num < self.max_attempts:
                if verbose:
                    print(f"\n{'─'*60}")
                    print("REFLECTION PHASE")
                    print('─'*60)

                reflection = self._reflect(task, attempts, verbose)
                self.reflections.append(reflection)

        # Max attempts reached
        return {
            'success': False,
            'output': attempts[-1].output if attempts else None,
            'attempts': len(attempts),
            'reflections': self.reflections,
            'attempt_history': attempts
        }

    def _execute_attempt(
        self,
        task: str,
        attempt_num: int,
        verbose: bool
    ) -> tuple:
        """Execute one attempt at the task."""
        # Build prompt with reflection history
        prompt = self._build_attempt_prompt(task, attempt_num)

        if verbose:
            print(f"Executing with {len(self.reflections)} past reflections...")

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        trajectory = response.content[0].text.strip()

        # Extract final answer
        output = self._extract_output(trajectory)

        return trajectory, output

    def _build_attempt_prompt(self, task: str, attempt_num: int) -> str:
        """Build prompt including past reflections."""
        parts = [f"Task: {task}\n"]

        if self.reflections:
            parts.append("Previous attempts and reflections:\n")
            for i, refl in enumerate(self.reflections, 1):
                parts.append(f"\nAttempt {i} Reflection:")
                parts.append(f"- Analysis: {refl.failure_analysis}")
                parts.append(f"- New Strategy: {refl.new_strategy}\n")

            parts.append(f"Now make attempt {attempt_num}, applying these insights.")
        else:
            parts.append("This is your first attempt.")

        parts.append("\nSolve the task step by step. End with 'ANSWER: [your answer]'")

        return "\n".join(parts)

    def _extract_output(self, trajectory: str) -> str:
        """Extract final output from trajectory."""
        if "ANSWER:" in trajectory:
            return trajectory.split("ANSWER:")[-1].strip()

        # Fallback: return last line
        lines = [l.strip() for l in trajectory.split('\n') if l.strip()]
        return lines[-1] if lines else trajectory

    def _reflect(
        self,
        task: str,
        attempts: List[Attempt],
        verbose: bool
    ) -> Reflection:
        """Generate reflection on failed attempts."""
        last_attempt = attempts[-1]

        prompt = f"""Task: {task}

Latest attempt failed with this trajectory:
{last_attempt.trajectory}

Output: {last_attempt.output}
Evaluator Feedback: {last_attempt.feedback}

Previous attempts: {len(attempts) - 1}

Analyze this failure:
1. What went wrong?
2. Why did this approach fail?
3. What insights can you draw?
4. What strategy should be tried next?

Format your response as:
FAILURE ANALYSIS: [analysis]
INSIGHTS: [key insights]
NEW STRATEGY: [specific strategy for next attempt]"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        reflection_text = response.content[0].text.strip()

        if verbose:
            print(reflection_text)

        return self._parse_reflection(reflection_text)

    def _parse_reflection(self, text: str) -> Reflection:
        """Parse reflection text into structured format."""
        analysis = ""
        insights = []
        strategy = ""

        for line in text.split('\n'):
            if line.startswith("FAILURE ANALYSIS:"):
                analysis = line.replace("FAILURE ANALYSIS:", "").strip()
            elif line.startswith("INSIGHTS:"):
                insights_text = line.replace("INSIGHTS:", "").strip()
                insights = [insights_text] if insights_text else []
            elif line.startswith("NEW STRATEGY:"):
                strategy = line.replace("NEW STRATEGY:", "").strip()

        return Reflection(
            failure_analysis=analysis or text[:200],
            insights=insights,
            new_strategy=strategy or "Try alternative approach"
        )


# Example Usage
def simple_evaluator(output: str) -> tuple:
    """Simple evaluator for demonstration."""
    # Check if output contains expected answer
    if "42" in output:
        return True, "Correct answer found"
    else:
        return False, "Answer incorrect or missing"


# Create agent
agent = ReflexionAgent(
    api_key="your-api-key",
    evaluator=simple_evaluator,
    max_attempts=3
)

# Run task
result = agent.solve(
    "What is the answer to life, the universe, and everything?",
    verbose=True
)

print("\n" + "="*60)
print("FINAL RESULT")
print("="*60)
print(f"Success: {result['success']}")
print(f"Attempts: {result['attempts']}")
print(f"Output: {result['output']}")
```

---

## Sample Code

### Code Debugging with Reflexion

```python
class CodeDebuggingReflexion:
    """Use Reflexion for iterative code debugging."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.reflections = []

    def debug(self, buggy_code: str, error_message: str, tests: List[str]) -> Dict:
        """Debug code using reflexion."""
        max_attempts = 5

        for attempt in range(1, max_attempts + 1):
            print(f"\n--- Attempt {attempt} ---")

            # Generate fix
            fixed_code = self._generate_fix(
                buggy_code,
                error_message,
                attempt
            )

            # Test the fix
            passed, test_output = self._run_tests(fixed_code, tests)

            if passed:
                return {
                    'success': True,
                    'fixed_code': fixed_code,
                    'attempts': attempt,
                    'reflections': self.reflections
                }

            # Reflect on failure
            if attempt < max_attempts:
                reflection = self._reflect_on_failure(
                    buggy_code,
                    fixed_code,
                    test_output,
                    attempt
                )
                self.reflections.append(reflection)
                print(f"Reflection: {reflection}")

        return {
            'success': False,
            'attempts': max_attempts,
            'reflections': self.reflections
        }

    def _generate_fix(
        self,
        code: str,
        error: str,
        attempt_num: int
    ) -> str:
        """Generate code fix using past reflections."""
        prompt = f"""Fix this buggy code:

```python
{code}
```

Error: {error}
"""

        if self.reflections:
            prompt += "\n\nPast reflections from failed attempts:\n"
            for i, refl in enumerate(self.reflections, 1):
                prompt += f"{i}. {refl}\n"
            prompt += f"\nAttempt {attempt_num}: Apply these insights to create a better fix."

        prompt += "\n\nProvide only the fixed code:"

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        # Extract code from response
        output = response.content[0].text
        if "```python" in output:
            code_block = output.split("```python")[1].split("```")[0]
            return code_block.strip()
        return output.strip()

    def _run_tests(self, code: str, tests: List[str]) -> tuple:
        """Run tests on code (simulated)."""
        # In production, actually execute tests
        # For demo, simulate
        import random
        passed = random.random() > 0.7  # 30% pass rate for demo
        feedback = "Tests passed" if passed else "Test failed: assertion error in test_case_1"
        return passed, feedback

    def _reflect_on_failure(
        self,
        original_code: str,
        attempted_fix: str,
        test_output: str,
        attempt_num: int
    ) -> str:
        """Reflect on why fix failed."""
        prompt = f"""Analyze why this code fix failed:

Original buggy code:
{original_code}

Attempted fix (attempt {attempt_num}):
{attempted_fix}

Test output: {test_output}

Provide brief analysis of what went wrong and what to try differently."""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()


# Usage
debugger = CodeDebuggingReflexion(api_key="your-key")

buggy_code = """
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)
"""

error = "ZeroDivisionError: division by zero"
tests = ["assert calculate_average([]) returns None"]

result = debugger.debug(buggy_code, error, tests)
print(f"{'Success!' if result['success'] else 'Failed'}")
```

---

## Known Uses

### Academic Research
- **Shinn et al. (2023):** "Reflexion: Language Agents with Verbal Reinforcement Learning"
  - Applied to code generation, decision-making, reasoning tasks
  - Showed improvements over ReAct on complex benchmarks

### Applications

1. **Code Generation:**
   - HumanEval, MBPP benchmarks
   - Iteratively fix compilation/test errors
   - Learn from runtime failures

2. **Interactive Decision Making:**
   - ALFWorld environment
   - WebShop navigation
   - Learn from action consequences

3. **Question Answering:**
   - HotpotQA multi-hop reasoning
   - Reflect on incorrect reasoning paths
   - Refine search strategies

4. **Agent Development:**
   - agent-patterns.readthedocs.io documentation
   - Production agent frameworks
   - LangGraph reflexion nodes

---

## Related Patterns

### Extends
- **ReAct:** Reflexion = ReAct + Reflection loop

### Composed With
- **Chain-of-Thought:** Use CoT within each attempt
- **Self-Consistency:** Combine reflection with voting

### Alternatives
- **ReAct:** Simpler, no learning across attempts
- **Fine-Tuning:** Parameter updates instead of reflection
- **Prompt Refinement:** Manually improve prompts

### Similar To
- **Trial-and-Error Learning:** But with explicit reflection
- **Meta-Learning:** Learning to learn, but prompt-based

---

## References

1. Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). *Reflexion: Language agents with verbal reinforcement learning.* arXiv:2303.11366.

2. Agent Patterns Documentation. *Reflexion Pattern.* https://agent-patterns.readthedocs.io/en/latest/patterns/reflexion.html

3. LangGraph. *Reflexion Implementation.* https://langchain-ai.github.io/langgraph/tutorials/reflexion/reflexion/

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
