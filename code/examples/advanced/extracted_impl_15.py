"""
Extracted from: Example: Minimal Evaluation Code
Original length: 392 lines
Language: python

This is the complete implementation referenced in the guide.
"""

"""
Evaluation and Benchmarking Framework
Minimal implementation showing core evaluation patterns for agent workflows.
"""

import time
import statistics
from typing import List, Dict, Any, Callable, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class TestCase:
    """A single test case for evaluation."""
    id: str
    input: str
    expected_output: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvaluationResult:
    """Result of evaluating a single test case."""
    test_case_id: str
    success: bool
    actual_output: str
    expected_output: Optional[str]
    latency_ms: float
    tokens_used: int
    cost_usd: float
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BenchmarkReport:
    """Comprehensive benchmark report."""
    workflow_name: str
    test_suite: str
    timestamp: str
    results: List[EvaluationResult]
    summary: Dict[str, Any]


def evaluate_success_rate(workflow: Any, test_cases: List[TestCase]) -> float:
    """
    Measure success rate across test cases.

    Args:
        workflow: The workflow to evaluate
        test_cases: List of test cases to run

    Returns:
        Success rate as a float between 0 and 1
    """
    successes = 0
    total = len(test_cases)

    for test_case in test_cases:
        try:
            output = workflow.execute(test_case.input)

            # Evaluate success based on expected output
            if test_case.expected_output:
                success = evaluate_match(output, test_case.expected_output)
            else:
                # If no expected output, check for non-empty response
                success = output and len(output.strip()) > 0

            if success:
                successes += 1

        except Exception as e:
            # Execution failure counts as unsuccessful
            print(f"Test case {test_case.id} failed: {e}")
            continue

    return successes / total if total > 0 else 0.0


def evaluate_match(actual: str, expected: str,
                   fuzzy: bool = True, threshold: float = 0.8) -> bool:
    """
    Evaluate if actual output matches expected output.

    Args:
        actual: Actual output from workflow
        expected: Expected output
        fuzzy: Use fuzzy matching (for semantic equivalence)
        threshold: Similarity threshold for fuzzy matching

    Returns:
        True if outputs match, False otherwise
    """
    if not fuzzy:
        # Exact match
        return actual.strip() == expected.strip()

    # Simple fuzzy match using token overlap
    actual_tokens = set(actual.lower().split())
    expected_tokens = set(expected.lower().split())

    if not expected_tokens:
        return False

    overlap = len(actual_tokens & expected_tokens)
    similarity = overlap / len(expected_tokens)

    return similarity >= threshold


def measure_latency(workflow: Any, task: str, runs: int = 5) -> Dict[str, float]:
    """
    Measure latency statistics for a workflow on a given task.

    Args:
        workflow: The workflow to measure
        task: Input task to execute
        runs: Number of runs to average over

    Returns:
        Dictionary with latency statistics (mean, median, p95, p99)
    """
    latencies = []

    for _ in range(runs):
        start_time = time.time()
        try:
            workflow.execute(task)
            end_time = time.time()
            latencies.append((end_time - start_time) * 1000)  # Convert to ms
        except Exception as e:
            print(f"Latency measurement failed: {e}")
            continue

    if not latencies:
        return {
            "mean": 0.0,
            "median": 0.0,
            "p95": 0.0,
            "p99": 0.0,
            "min": 0.0,
            "max": 0.0
        }

    latencies.sort()

    return {
        "mean": statistics.mean(latencies),
        "median": statistics.median(latencies),
        "p95": latencies[int(len(latencies) * 0.95)] if len(latencies) > 1 else latencies[0],
        "p99": latencies[int(len(latencies) * 0.99)] if len(latencies) > 1 else latencies[0],
        "min": min(latencies),
        "max": max(latencies)
    }


class CostTracker:
    """Track token usage and API costs for LLM workflows."""

    def __init__(self, model: str):
        """
        Initialize cost tracker.

        Args:
            model: Model name (e.g., "claude-sonnet-4", "gpt-4")
        """
        self.model = model
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.api_calls = 0

        # Pricing per 1M tokens (update with current rates)
        self.pricing = {
            "claude-sonnet-4": {"input": 3.00, "output": 15.00},
            "claude-opus-4": {"input": 15.00, "output": 75.00},
            "gpt-4": {"input": 30.00, "output": 60.00},
            "gpt-3.5-turbo": {"input": 0.50, "output": 1.50}
        }

    def track_call(self, input_tokens: int, output_tokens: int):
        """
        Track a single API call.

        Args:
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens generated
        """
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.api_calls += 1

    def get_total_cost(self) -> float:
        """
        Calculate total cost in USD.

        Returns:
            Total cost in dollars
        """
        if self.model not in self.pricing:
            # Default to reasonable estimate if model not in pricing table
            return (self.total_input_tokens + self.total_output_tokens) * 0.000001 * 5.0

        pricing = self.pricing[self.model]

        input_cost = (self.total_input_tokens / 1_000_000) * pricing["input"]
        output_cost = (self.total_output_tokens / 1_000_000) * pricing["output"]

        return input_cost + output_cost

    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary of tracked costs.

        Returns:
            Dictionary with cost breakdown
        """
        return {
            "model": self.model,
            "api_calls": self.api_calls,
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "total_cost_usd": self.get_total_cost(),
            "cost_per_call": (
                self.get_total_cost() / self.api_calls if self.api_calls > 0 else 0.0
            )
        }

    def reset(self):
        """Reset all tracked metrics."""
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.api_calls = 0


class BenchmarkSuite:
    """Comprehensive benchmark suite for agent workflows."""

    def __init__(self, name: str):
        """
        Initialize benchmark suite.

        Args:
            name: Name of the benchmark suite
        """
        self.name = name
        self.test_cases: List[TestCase] = []

    def add_test_case(self, test_case: TestCase):
        """Add a test case to the suite."""
        self.test_cases.append(test_case)

    def run_benchmark(self, workflow: Any,
                     verbose: bool = True) -> BenchmarkReport:
        """
        Run complete benchmark suite on a workflow.

        Args:
            workflow: The workflow to benchmark
            verbose: Print progress information

        Returns:
            BenchmarkReport with detailed results
        """
        if verbose:
            print(f"Running benchmark suite: {self.name}")
            print(f"Test cases: {len(self.test_cases)}")
            print()

        results = []
        cost_tracker = CostTracker(model="claude-sonnet-4")

        for i, test_case in enumerate(self.test_cases, 1):
            if verbose:
                print(f"[{i}/{len(self.test_cases)}] {test_case.id}")

            # Measure execution
            start_time = time.time()
            error = None
            actual_output = ""

            try:
                actual_output = workflow.execute(test_case.input)
                success = evaluate_match(
                    actual_output,
                    test_case.expected_output or "",
                    fuzzy=True
                )
            except Exception as e:
                success = False
                error = str(e)

            end_time = time.time()
            latency_ms = (end_time - start_time) * 1000

            # Track tokens (would come from actual API response)
            tokens_used = len(test_case.input.split()) + len(actual_output.split())
            cost_tracker.track_call(
                input_tokens=len(test_case.input.split()),
                output_tokens=len(actual_output.split())
            )

            result = EvaluationResult(
                test_case_id=test_case.id,
                success=success,
                actual_output=actual_output,
                expected_output=test_case.expected_output,
                latency_ms=latency_ms,
                tokens_used=tokens_used,
                cost_usd=cost_tracker.get_total_cost(),
                error=error
            )

            results.append(result)

        # Generate summary
        summary = self._generate_summary(results, cost_tracker)

        if verbose:
            print("\nBenchmark Summary:")
            print(f"  Success rate: {summary['success_rate']:.1%}")
            print(f"  Mean latency: {summary['mean_latency_ms']:.1f}ms")
            print(f"  Total cost: ${summary['total_cost_usd']:.4f}")

        return BenchmarkReport(
            workflow_name=workflow.__class__.__name__,
            test_suite=self.name,
            timestamp=datetime.now().isoformat(),
            results=results,
            summary=summary
        )

    def _generate_summary(self, results: List[EvaluationResult],
                         cost_tracker: CostTracker) -> Dict[str, Any]:
        """Generate summary statistics from results."""
        total = len(results)
        successes = sum(1 for r in results if r.success)
        latencies = [r.latency_ms for r in results]

        return {
            "total_tests": total,
            "successes": successes,
            "failures": total - successes,
            "success_rate": successes / total if total > 0 else 0.0,
            "mean_latency_ms": statistics.mean(latencies) if latencies else 0.0,
            "median_latency_ms": statistics.median(latencies) if latencies else 0.0,
            "p95_latency_ms": (
                latencies[int(len(latencies) * 0.95)]
                if len(latencies) > 1 else (latencies[0] if latencies else 0.0)
            ),
            "total_cost_usd": cost_tracker.get_total_cost(),
            "cost_per_test_usd": (
                cost_tracker.get_total_cost() / total if total > 0 else 0.0
            )
        }


# Example usage
if __name__ == "__main__":
    # Create test suite
    suite = BenchmarkSuite("Documentation Q&A Tests")

    # Add test cases
    suite.add_test_case(TestCase(
        id="test-001",
        input="What is asyncio?",
        expected_output="Asyncio is Python's library for asynchronous programming"
    ))

    suite.add_test_case(TestCase(
        id="test-002",
        input="How do I create a coroutine?",
        expected_output="Use async def to define a coroutine function"
    ))

    # Mock workflow for demonstration
    class MockWorkflow:
        def execute(self, input_text):
            return f"Answer to: {input_text}"

    workflow = MockWorkflow()

    # Run benchmark
    report = suite.run_benchmark(workflow, verbose=True)

    # Print detailed results
    print("\nDetailed Results:")
    for result in report.results:
        status = "PASS" if result.success else "FAIL"
        print(f"  {result.test_case_id}: {status} ({result.latency_ms:.1f}ms)")