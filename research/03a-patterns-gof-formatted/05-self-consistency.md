# Self-Consistency Pattern

## Pattern Name and Classification

**Name:** Self-Consistency
**Classification:** Reasoning Reliability Pattern
**Category:** Behavioral Pattern

---

## Intent

Improve the reliability and accuracy of language model reasoning by generating multiple independent reasoning paths for the same problem, then selecting the most consistent answer through majority voting, thereby reducing the impact of single-path errors.

---

## Also Known As

- Ensemble Reasoning Pattern
- Multi-Path Voting
- Consistency-Based Decoding
- Sample-and-Vote Pattern

---

## Motivation

### Problem Scenario

You're building a math tutoring system. A student asks:

> "A store has 15 apples. They sell 7 apples and then receive a delivery that triples their remaining stock. How many apples do they have now?"

Using standard Chain-of-Thought, you might get:

**Attempt 1:**
```
Step 1: Start with 15 apples
Step 2: Sell 7: 15 - 7 = 8
Step 3: Delivery triples stock: 8 × 3 = 24
Answer: 24 apples ✓
```

But LLMs can make errors. Another run might produce:

**Attempt 2:**
```
Step 1: Start with 15 apples
Step 2: Sell 7: 15 - 7 = 8
Step 3: Receive delivery of 3 apples: 8 + 3 = 11
Answer: 11 apples ✗ (misunderstood "triples")
```

**Problem:** A single reasoning path can contain errors due to:
- Misunderstanding problem
- Arithmetic mistakes
- Ambiguous phrasing
- Model hallucination

### Solution

Generate multiple independent reasoning paths and vote:

```
Run 1: ... → 24 apples
Run 2: ... → 24 apples
Run 3: ... → 11 apples  (error: misread "triples")
Run 4: ... → 24 apples
Run 5: ... → 24 apples

Majority Vote: 24 apples (4/5) ✓
Confidence: 80%
```

By sampling diverse reasoning paths and selecting the most consistent answer, Self-Consistency reduces the risk of single-path errors.

---

## Applicability

Use Self-Consistency when:

- **Accuracy is critical:** Math, logic, medical, financial domains
- **Single errors are costly:** Wrong answer has serious consequences
- **Problem has deterministic answer:** Clear correct solution exists
- **Can afford extra compute:** Multiple LLM calls acceptable
- **Reasoning is complex:** Multi-step problems prone to errors
- **Confidence estimates needed:** Voting provides implicit confidence

Do NOT use when:
- **Creative/open-ended tasks:** No "correct" answer (poetry, brainstorming)
- **Extremely tight latency:** Multiple runs too slow
- **Very limited budget:** Cannot afford N× cost
- **Trivial queries:** Single-shot is already 100% accurate
- **Subjective questions:** No objective correctness criterion

---

## Structure

### Process Architecture

```
              Problem
                 |
    ┌────────────┼────────────┐
    |            |            |
    v            v            v
 Path 1       Path 2  ...  Path N
(CoT Run 1)  (CoT Run 2)  (CoT Run N)
    |            |            |
    v            v            v
 Answer 1     Answer 2     Answer N
    |            |            |
    └────────────┼────────────┘
                 |
                 v
         ┌───────────────┐
         │ Majority Vote │
         └───────────────┘
                 |
                 v
         Final Answer
      (with confidence)
```

### Algorithm Flow

```
1. Input: Problem P, Number of samples N

2. For i = 1 to N:
     Generate reasoning path using CoT
     Extract answer A[i]

3. Count frequency of each unique answer

4. Select answer with highest frequency

5. Return:
     - Most common answer
     - Confidence = frequency / N
     - Distribution of answers
```

---

## Participants

### 1. Problem Sampler
**Responsibilities:**
- Takes input problem
- Generates N independent reasoning attempts
- Ensures diversity through sampling parameters

### 2. Reasoning Generator (LLM with CoT)
**Responsibilities:**
- Produces Chain-of-Thought reasoning for each sample
- Generates final answer for each path
- Operates independently across samples

### 3. Answer Extractor
**Responsibilities:**
- Parses reasoning output
- Extracts final answer
- Normalizes answers for comparison

### 4. Voting Mechanism
**Responsibilities:**
- Collects all N answers
- Counts frequency of each unique answer
- Determines majority/plurality winner
- Calculates confidence score

### 5. Self-Consistency Orchestrator
**Responsibilities:**
- Coordinates entire process
- Manages parallel or sequential execution
- Aggregates results
- Returns final answer with metadata

---

## Collaborations

### Interaction Sequence

1. **User** submits problem to **Orchestrator**
2. **Orchestrator** initializes **Problem Sampler** with N samples
3. **For each sample:**
   - **Sampler** calls **Reasoning Generator** (LLM with CoT)
   - **Generator** produces reasoning path and answer
   - **Answer Extractor** parses output
4. **Orchestrator** passes all answers to **Voting Mechanism**
5. **Voting Mechanism** counts frequencies, determines winner
6. **Orchestrator** returns result to **User**

### Sequence Diagram

```
User  Orchestrator  Sampler  LLM(CoT)  Extractor  Voter
 |         |          |         |          |        |
 |--query->|          |         |          |        |
 |         |--init N->|         |          |        |
 |         |          |-------->|          |        |
 |         |          |<-path1--|          |        |
 |         |          |--parse1----------->|        |
 |         |          |<-answer1-----------|        |
 |         |          |         |          |        |
 |         |          |-------->|          |        |
 |         |          |<-path2--|          |        |
 |         |          |--parse2----------->|        |
 |         |          |<-answer2-----------|        |
 |         |          |         |          |        |
 |         |          ... (N times total)  |        |
 |         |          |         |          |        |
 |         |--all answers------------------>        |
 |         |<--majority + confidence--------|        |
 |<-result-|          |         |          |        |
```

---

## Consequences

### Benefits

1. **Improved Accuracy:**
   - Research shows significant gains on reasoning tasks
   - Reduces single-path error rate
   - Majority voting filters out outlier mistakes

2. **Confidence Estimation:**
   - Voting percentage indicates answer reliability
   - Low confidence signals ambiguity or difficulty
   - Can trigger human review for low-confidence cases

3. **Robustness:**
   - Less sensitive to prompt variations
   - More stable across different phrasings
   - Handles ambiguous problems better

4. **Error Detection:**
   - Can identify when model is uncertain (split votes)
   - Exposes reasoning inconsistencies
   - Helps find edge cases

5. **Works with Existing Methods:**
   - Drop-in enhancement for Chain-of-Thought
   - Combines with other patterns (ToT, ReAct)
   - Framework-agnostic

### Drawbacks

1. **N× Cost Increase:**
   - Requires N LLM calls (typically N=5-40)
   - Proportional increase in API costs
   - Higher token usage

2. **N× Latency (if sequential):**
   - Sequential execution takes N times longer
   - Can parallelize but limited by rate limits
   - Not suitable for real-time applications

3. **Only Helps with Stochastic Errors:**
   - If model consistently makes same mistake, voting won't help
   - Systematic biases remain
   - Cannot fix fundamental knowledge gaps

4. **Answer Extraction Challenges:**
   - Must reliably parse answers from diverse outputs
   - Slight variations in format can split votes
   - Requires robust normalization

5. **No Guarantee:**
   - Majority can still be wrong (all paths make same error)
   - Confidence ≠ correctness
   - Can provide false sense of security

---

## Implementation

### Basic Python Implementation

```python
from typing import List, Dict, Tuple
from collections import Counter
import anthropic

class SelfConsistency:
    """
    Implements Self-Consistency pattern with Chain-of-Thought.
    """

    def __init__(
        self,
        api_key: str,
        num_samples: int = 5,
        temperature: float = 0.7,
        model: str = "claude-sonnet-4-5"
    ):
        """
        Args:
            api_key: Anthropic API key
            num_samples: Number of reasoning paths to generate
            temperature: Sampling temperature (>0 for diversity)
            model: Model name
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.num_samples = num_samples
        self.temperature = temperature
        self.model = model

    def solve(self, problem: str, cot_prompt: str = None) -> Dict:
        """
        Solve problem using Self-Consistency.

        Args:
            problem: The problem to solve
            cot_prompt: Optional Chain-of-Thought prompt template

        Returns:
            dict with 'answer', 'confidence', 'distribution', 'reasoning_paths'
        """
        # Generate multiple reasoning paths
        reasoning_paths = []
        answers = []

        for i in range(self.num_samples):
            print(f"Generating path {i+1}/{self.num_samples}...")
            path, answer = self._generate_reasoning_path(problem, cot_prompt)
            reasoning_paths.append(path)
            answers.append(answer)

        # Vote on answers
        final_answer, confidence, distribution = self._majority_vote(answers)

        return {
            'answer': final_answer,
            'confidence': confidence,
            'distribution': distribution,
            'reasoning_paths': reasoning_paths,
            'all_answers': answers
        }

    def _generate_reasoning_path(
        self,
        problem: str,
        cot_prompt: str = None
    ) -> Tuple[str, str]:
        """Generate a single Chain-of-Thought reasoning path."""
        if cot_prompt is None:
            cot_prompt = f"""Solve this problem step by step:

{problem}

Let's think through this carefully:"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            temperature=self.temperature,  # >0 for diversity
            messages=[{"role": "user", "content": cot_prompt}]
        )

        reasoning = response.content[0].text.strip()
        answer = self._extract_answer(reasoning)

        return reasoning, answer

    def _extract_answer(self, reasoning: str) -> str:
        """Extract final answer from reasoning text."""
        # Look for common answer indicators
        lines = reasoning.split('\n')

        for line in reversed(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in
                   ['answer:', 'therefore', 'final answer', 'result:']):
                # Extract the answer part
                for separator in [':', 'is', 'equals', '=']:
                    if separator in line:
                        answer = line.split(separator)[-1].strip()
                        return self._normalize_answer(answer)

        # Fallback: take last non-empty line
        for line in reversed(lines):
            if line.strip():
                return self._normalize_answer(line.strip())

        return "No answer found"

    def _normalize_answer(self, answer: str) -> str:
        """Normalize answer for comparison."""
        # Remove common punctuation
        answer = answer.strip(' .?,!;')

        # Extract numeric answers
        import re
        numbers = re.findall(r'-?\d+\.?\d*', answer)
        if numbers:
            # Return first number found
            return numbers[0]

        # Return lowercase for text answers
        return answer.lower()

    def _majority_vote(
        self,
        answers: List[str]
    ) -> Tuple[str, float, Dict[str, int]]:
        """Perform majority voting on answers."""
        # Count frequency of each answer
        counter = Counter(answers)

        # Get most common answer
        most_common = counter.most_common(1)[0]
        majority_answer = most_common[0]
        count = most_common[1]

        # Calculate confidence
        confidence = count / len(answers)

        # Distribution
        distribution = dict(counter)

        return majority_answer, confidence, distribution


# Usage Example
def math_word_problem_example():
    """Example: Math word problem with self-consistency."""
    sc = SelfConsistency(
        api_key="your-api-key",
        num_samples=5,
        temperature=0.8  # Higher for more diversity
    )

    problem = """A bakery made 48 cupcakes. They sold 3/4 of them in the morning.
Then they made 12 more cupcakes. How many cupcakes do they have now?"""

    result = sc.solve(problem)

    print("="*60)
    print("SELF-CONSISTENCY RESULTS")
    print("="*60)
    print(f"\nProblem: {problem}\n")

    print("All Reasoning Paths:")
    for i, (path, answer) in enumerate(zip(
        result['reasoning_paths'],
        result['all_answers']
    ), 1):
        print(f"\n--- Path {i} ---")
        print(path[:200] + "..." if len(path) > 200 else path)
        print(f"Answer: {answer}")

    print("\n" + "="*60)
    print("FINAL RESULT")
    print("="*60)
    print(f"Answer: {result['answer']}")
    print(f"Confidence: {result['confidence']:.1%}")
    print(f"\nVote Distribution:")
    for answer, count in result['distribution'].items():
        pct = (count / len(result['all_answers'])) * 100
        print(f"  {answer}: {count} votes ({pct:.1f}%)")

# Run example
math_word_problem_example()
```

### Parallel Execution Version

```python
import asyncio
from typing import List
import anthropic

class AsyncSelfConsistency:
    """Self-Consistency with parallel path generation."""

    def __init__(self, api_key: str, num_samples: int = 5):
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.num_samples = num_samples

    async def solve(self, problem: str) -> Dict:
        """Solve with parallel reasoning paths."""
        # Generate all paths in parallel
        tasks = [
            self._generate_path(problem)
            for _ in range(self.num_samples)
        ]

        results = await asyncio.gather(*tasks)

        paths = [r[0] for r in results]
        answers = [r[1] for r in results]

        # Vote
        final_answer, confidence, distribution = self._vote(answers)

        return {
            'answer': final_answer,
            'confidence': confidence,
            'distribution': distribution,
            'paths': paths
        }

    async def _generate_path(self, problem: str) -> Tuple[str, str]:
        """Generate single path asynchronously."""
        response = await self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            temperature=0.7,
            messages=[{
                "role": "user",
                "content": f"Solve step by step:\n\n{problem}"
            }]
        )

        reasoning = response.content[0].text
        answer = self._extract_answer(reasoning)
        return reasoning, answer

    # ... (other methods same as synchronous version)


# Async usage
async def run_async_example():
    sc = AsyncSelfConsistency(api_key="your-key", num_samples=10)
    result = await sc.solve("What is 15% of 240?")
    print(f"Answer: {result['answer']} ({result['confidence']:.0%} confidence)")

# Run
asyncio.run(run_async_example())
```

---

## Sample Code

### Complete Example with Logging

```python
from typing import List, Dict, Tuple
from collections import Counter
from dataclasses import dataclass
import anthropic
import json

@dataclass
class SelfConsistencyResult:
    """Result from self-consistency solving."""
    final_answer: str
    confidence: float
    all_answers: List[str]
    reasoning_paths: List[str]
    vote_distribution: Dict[str, int]
    metadata: Dict

class SelfConsistencySolver:
    """Production-ready self-consistency implementation."""

    def __init__(
        self,
        api_key: str,
        num_samples: int = 5,
        temperature: float = 0.7,
        model: str = "claude-sonnet-4-5",
        verbose: bool = False
    ):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.num_samples = num_samples
        self.temperature = temperature
        self.model = model
        self.verbose = verbose

    def solve(self, problem: str, examples: List[Dict] = None) -> SelfConsistencyResult:
        """
        Solve problem with self-consistency.

        Args:
            problem: Problem to solve
            examples: Optional few-shot examples for CoT

        Returns:
            SelfConsistencyResult with answer and metadata
        """
        if self.verbose:
            print(f"Solving with {self.num_samples} samples (T={self.temperature})...")

        # Generate reasoning paths
        paths = []
        answers = []

        for i in range(self.num_samples):
            if self.verbose:
                print(f"  Sample {i+1}/{self.num_samples}...", end='')

            path, answer = self._generate_sample(problem, examples)
            paths.append(path)
            answers.append(answer)

            if self.verbose:
                print(f" → {answer}")

        # Majority vote
        counter = Counter(answers)
        majority_answer, count = counter.most_common(1)[0]
        confidence = count / self.num_samples

        if self.verbose:
            print(f"\nVoting results:")
            for ans, cnt in counter.most_common():
                pct = (cnt / self.num_samples) * 100
                marker = "✓" if ans == majority_answer else " "
                print(f"  {marker} {ans}: {cnt}/{self.num_samples} ({pct:.1f}%)")

        return SelfConsistencyResult(
            final_answer=majority_answer,
            confidence=confidence,
            all_answers=answers,
            reasoning_paths=paths,
            vote_distribution=dict(counter),
            metadata={
                'num_samples': self.num_samples,
                'temperature': self.temperature,
                'model': self.model,
                'unique_answers': len(counter)
            }
        )

    def _generate_sample(
        self,
        problem: str,
        examples: List[Dict] = None
    ) -> Tuple[str, str]:
        """Generate one reasoning sample."""
        prompt = self._build_prompt(problem, examples)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            temperature=self.temperature,
            messages=[{"role": "user", "content": prompt}]
        )

        reasoning = response.content[0].text.strip()
        answer = self._extract_answer(reasoning)

        return reasoning, answer

    def _build_prompt(self, problem: str, examples: List[Dict] = None) -> str:
        """Build Chain-of-Thought prompt."""
        parts = []

        if examples:
            parts.append("Here are some examples:\n")
            for ex in examples:
                parts.append(f"Q: {ex['question']}")
                parts.append(f"A: {ex['reasoning']}\n")

        parts.append(f"Q: {problem}")
        parts.append("A: Let's solve this step by step:")

        return "\n".join(parts)

    def _extract_answer(self, reasoning: str) -> str:
        """Extract and normalize final answer."""
        # Look for answer markers
        for marker in ["Answer:", "Therefore,", "Result:", "Final answer:"]:
            if marker in reasoning:
                answer = reasoning.split(marker)[-1].strip()
                return self._normalize(answer.split('\n')[0])

        # Fallback: last non-empty line
        lines = [l.strip() for l in reasoning.split('\n') if l.strip()]
        if lines:
            return self._normalize(lines[-1])

        return "unknown"

    def _normalize(self, answer: str) -> str:
        """Normalize answer for comparison."""
        import re

        # Remove punctuation
        answer = answer.strip(' .!?,;:')

        # Extract numbers
        numbers = re.findall(r'-?\d+\.?\d*', answer)
        if numbers:
            return numbers[0]

        # Lowercase text
        return answer.lower()

    def save_results(self, result: SelfConsistencyResult, filename: str):
        """Save results to JSON file."""
        data = {
            'final_answer': result.final_answer,
            'confidence': result.confidence,
            'all_answers': result.all_answers,
            'vote_distribution': result.vote_distribution,
            'metadata': result.metadata,
            'reasoning_paths': result.reasoning_paths
        }

        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)


# Usage
solver = SelfConsistencySolver(
    api_key="your-key",
    num_samples=7,
    temperature=0.8,
    verbose=True
)

problem = "If 5 workers can build 5 widgets in 5 days, how many days does it take 100 workers to build 100 widgets?"

result = solver.solve(problem)

print(f"\n{'='*60}")
print(f"Final Answer: {result.final_answer}")
print(f"Confidence: {result.confidence:.1%}")
print(f"Unique answers: {result.metadata['unique_answers']}")

# Save detailed results
solver.save_results(result, "self_consistency_result.json")
```

---

## Known Uses

### Academic Research
- **Wang et al. (2022):** "Self-Consistency Improves Chain of Thought Reasoning in Language Models"
  - Demonstrated improvements on arithmetic, commonsense, symbolic reasoning
  - Showed gains across multiple model sizes and tasks

### Industry Applications

1. **High-Stakes Decision Making:**
   - Medical diagnosis verification
   - Financial calculations
   - Legal document analysis

2. **Educational Systems:**
   - Math tutoring with confidence scores
   - Automated grading with verification
   - Problem-solving assistance

3. **Production LLM Systems:**
   - Content moderation (multiple classifications → vote)
   - Fact-checking (multiple retrievals → consensus)
   - Code generation (multiple attempts → best solution)

### Frameworks
- Integrated in LangChain for reliability
- Used in production by OpenAI, Anthropic for critical tasks
- Part of evaluation benchmarks (GSM8K, MATH)

---

## Related Patterns

### Enhances
- **Chain-of-Thought:** Self-Consistency is CoT + voting
- **Tree-of-Thoughts:** Can apply voting at each tree level

### Composed With
- **ReAct:** Multiple ReAct runs with voting
- **Few-Shot Learning:** Use consistent examples across samples

### Alternatives
- **Single-Path CoT:** Faster but less reliable
- **Beam Search:** Explores paths but doesn't vote
- **Ensemble Models:** Different models instead of multiple runs

### Related Techniques
- **Temperature Sampling:** Enables diversity needed for voting
- **Top-k/Top-p Sampling:** Controls answer distribution
- **Calibration:** Adjusting confidence to match accuracy

---

## References

1. Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., & Zhou, D. (2022). *Self-consistency improves chain of thought reasoning in language models.* arXiv:2203.11171.

2. PromptingGuide.ai. *Self-Consistency.* https://www.promptingguide.ai/techniques/consistency

3. Learn Prompting. *Self-Consistency Prompting.* https://learnprompting.org/docs/intermediate/self_consistency

4. PromptHub Blog. *Self-Consistency and Universal Self-Consistency Prompting.* https://www.prompthub.us/blog/self-consistency-and-universal-self-consistency-prompting

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
