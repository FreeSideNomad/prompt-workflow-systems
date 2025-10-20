"""
Extracted from: Parallel Execution Version
Original length: 257 lines
Language: python

This is the complete implementation referenced in the guide.
"""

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
```python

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