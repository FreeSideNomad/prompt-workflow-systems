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
from typing import List, Dict, Optional
from dataclasses import dataclass
import anthropic

@dataclass
class Draft:
    """Represents one draft iteration."""
    content: str
    iteration: int
    score: float
    feedback: str

@dataclass
class EvaluationResult:
    """Result of evaluation."""
    approved: bool
    score: float
    feedback: str
    specific_issues: List[str]

class ClarifierLoop:
    """
    Implements Clarifier-Loop (Evaluator-Optimizer) pattern.
    """

    def __init__(
        self,
        api_key: str,
        quality_criteria: Dict[str, str],
        approval_threshold: float = 8.0,
        max_iterations: int = 4,
        generator_model: str = "claude-sonnet-4-5",
        evaluator_model: str = "claude-sonnet-4-5"
    ):
        """
        Args:
            api_key: Anthropic API key
            quality_criteria: Dict of criterion -> description
            approval_threshold: Score needed for approval (0-10)
            max_iterations: Maximum refinement iterations
            generator_model: Model for generation
            evaluator_model: Model for evaluation
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.criteria = quality_criteria
        self.threshold = approval_threshold
        self.max_iterations = max_iterations
        self.gen_model = generator_model
        self.eval_model = evaluator_model

    def generate_and_refine(
        self,
        task: str,
        initial_context: str = "",
        verbose: bool = True
    ) -> Dict:
        """
        Generate and iteratively refine output.

        Returns:
            dict with 'final_output', 'iterations', 'drafts', 'approved'
        """
        drafts: List[Draft] = []
        feedback_history = []

        for iteration in range(1, self.max_iterations + 1):
            if verbose:
                print(f"\n{'='*60}")
                print(f"ITERATION {iteration}/{self.max_iterations}")
                print('='*60)

            # Generate (or revise)
            if iteration == 1:
                content = self._generate_initial(task, initial_context, verbose)
            else:
                content = self._revise(
                    task,
                    drafts[-1].content,
                    drafts[-1].feedback,
                    verbose
                )

            # Evaluate
            eval_result = self._evaluate(content, task, verbose)

            draft = Draft(
                content=content,
                iteration=iteration,
                score=eval_result.score,
                feedback=eval_result.feedback
            )
            drafts.append(draft)

            if verbose:
                print(f"\nScore: {eval_result.score:.1f}/10")
                print(f"Approved: {eval_result.approved}")
                if not eval_result.approved:
                    print(f"Feedback: {eval_result.feedback}")

            if eval_result.approved:
                return {
                    'final_output': content,
                    'iterations': iteration,
                    'drafts': drafts,
                    'approved': True,
                    'final_score': eval_result.score
                }

        # Max iterations reached
        return {
            'final_output': drafts[-1].content,
            'iterations': self.max_iterations,
            'drafts': drafts,
            'approved': False,
            'final_score': drafts[-1].score
        }

    def _generate_initial(
        self,
        task: str,
        context: str,
        verbose: bool
    ) -> str:
        """Generate initial draft."""
        if verbose:
            print("Generating initial draft...")

        criteria_text = "\n".join([
            f"- {k}: {v}" for k, v in self.criteria.items()
        ])

        prompt = f"""Task: {task}

{f"Context: {context}" if context else ""}

Quality Criteria:
{criteria_text}

Generate output that meets these criteria:"""

        response = self.client.messages.create(
            model=self.gen_model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()

    def _revise(
        self,
        task: str,
        previous_draft: str,
        feedback: str,
        verbose: bool
    ) -> str:
        """Revise draft based on feedback."""
        if verbose:
            print("Revising based on feedback...")

        prompt = f"""Task: {task}

Previous Draft:
{previous_draft}

Feedback from Evaluator:
{feedback}

Revise the draft to address all feedback points. Improve where needed but keep what works well:"""

        response = self.client.messages.create(
            model=self.gen_model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()

    def _evaluate(
        self,
        content: str,
        task: str,
        verbose: bool
    ) -> EvaluationResult:
        """Evaluate content quality."""
        if verbose:
            print("Evaluating draft...")

        criteria_text = "\n".join([
            f"- {k}: {v}" for k, v in self.criteria.items()
        ])

        prompt = f"""Evaluate this output for the task: {task}

Output:
{content}

Quality Criteria:
{criteria_text}

Provide:
1. SCORE: Rate 0-10 overall quality
2. ASSESSMENT: For each criterion, state if met (✓) or not (✗)
3. FEEDBACK: Specific improvements needed (or "Excellent work" if approved)

Approval threshold: {self.threshold}/10

Format:
SCORE: [number]
ASSESSMENT:
- [criterion 1]: ✓/✗ [brief note]
- [criterion 2]: ✓/✗ [brief note]
...
FEEDBACK: [specific improvements or approval]
APPROVED: yes/no"""

        response = self.client.messages.create(
            model=self.eval_model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return self._parse_evaluation(response.content[0].text)

    def _parse_evaluation(self, text: str) -> EvaluationResult:
        """Parse evaluation response."""
        score = 0.0
        approved = False
        feedback = ""
        issues = []

        for line in text.split('\n'):
            line = line.strip()

            if line.startswith("SCORE:"):
                try:
                    score = float(line.split(':')[1].strip().split()[0])
                except:
                    score = 0.0

            elif line.startswith("APPROVED:"):
                approved = "yes" in line.lower()

            elif line.startswith("FEEDBACK:"):
                feedback = line.replace("FEEDBACK:", "").strip()

            elif "✗" in line:
                issues.append(line)

        # Auto-approve if score meets threshold
        if score >= self.threshold:
            approved = True

        return EvaluationResult(
            approved=approved,
            score=score,
            feedback=feedback or text[:200],
            specific_issues=issues
        )


# Usage Example
def documentation_example():
    """Example: API documentation generation with refinement."""

    criteria = {
        "Completeness": "All endpoints documented with methods, paths, parameters",
        "Authentication": "Auth requirements clearly stated",
        "Error Codes": "All possible error responses listed with codes",
        "Examples": "Working code examples provided",
        "Clarity": "Clear, concise descriptions"
    }

    loop = ClarifierLoop(
        api_key="your-api-key",
        quality_criteria=criteria,
        approval_threshold=8.5,
        max_iterations=4,
        verbose=True
    )

    task = "Document the POST /users API endpoint"

    result = loop.generate_and_refine(task)

    print("\n" + "="*60)
    print("FINAL RESULT")
    print("="*60)
    print(f"Approved: {result['approved']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Final Score: {result['final_score']:.1f}/10")
    print(f"\nFinal Output:\n{result['final_output']}")

# Run
documentation_example()
```

---

## Sample Code

### Document Writing with Quality Tracking

```python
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
```

---

## Known Uses

### Industry Applications

1. **Content Generation:**
   - Technical documentation (API docs, guides)
   - Marketing copy (landing pages, emails)
   - Report writing (business, research)

2. **Code Generation:**
   - Generate code → Review → Refactor
   - Test generation with coverage checks
   - Documentation generation

3. **Creative Writing:**
   - Story writing with quality checks
   - Article drafting and editing
   - Resume/cover letter optimization

4. **Business Documents:**
   - Proposal writing
   - Contract drafting
   - Policy documentation

### Framework Integration
- LangGraph: Evaluator-optimizer workflow
- CrewAI: Writer-editor agent pairs
- Custom agent systems: Common pattern for quality control

---

## Related Patterns

### Similar To
- **Planner-Executor-Critic:** Similar three-role, but PEC separates planning from execution. Clarifier-Loop focuses on iterative refinement of output.
- **Reflexion:** Both use feedback loops, but Reflexion focuses on learning across tasks, Clarifier-Loop on improving single output.

### Composed With
- **Chain-of-Thought:** Generator uses CoT for reasoning
- **Self-Consistency:** Generate multiple drafts, evaluate each, select best

### Alternatives
- **Single-Pass Generation:** Simpler, faster, lower quality
- **Human Review:** More accurate, slower, not scalable

### Variants
- **Multi-Evaluator:** Multiple critics with different expertise
- **Staged Refinement:** Different criteria at each stage
- **Competitive Generation:** Multiple generators, single evaluator

---

## References

1. LangChain. *Evaluator-Optimizer Workflow.* https://blog.langchain.com/how-to-think-about-agent-frameworks/

2. Google. *Agent Loop Patterns.* https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/

3. Anthropic. *Building Effective Agents.* https://www.anthropic.com/research/building-effective-agents

4. Agent Development Patterns. *Clarifier-Loop.* https://www.philschmid.de/agentic-pattern

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
