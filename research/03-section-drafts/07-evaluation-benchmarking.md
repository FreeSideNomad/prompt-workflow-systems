# Section 7: Evaluation and Benchmarking

## Introduction

How do you know if your agent workflow is good? This section covers:
- Metrics for evaluating agent performance
- Benchmarking strategies
- A/B testing workflows
- Quality assurance practices

---

## 1. Evaluation Metrics

### Task Success Rate

**Definition:** Percentage of tasks completed successfully.

```python
def evaluate_success_rate(workflow, test_cases: List[Dict]) -> float:
    """Measure success rate across test cases."""
    successes = 0

    for test in test_cases:
        result = workflow.execute(test["input"])

        if validate_output(result, test["expected"]):
            successes += 1

    return successes / len(test_cases)


# Example
test_cases = [
    {"input": "Calculate 2+2", "expected": "4"},
    {"input": "Calculate 10*5", "expected": "50"},
    # ...
]

success_rate = evaluate_success_rate(calculator_agent, test_cases)
print(f"Success rate: {success_rate:.1%}")  # 95.0%
```

### Output Quality Scores

**Definition:** Human or LLM-judged quality on defined criteria.

```python
def evaluate_quality(output: str, criteria: List[str]) -> Dict[str, float]:
    """Score output on multiple quality dimensions."""
    scores = {}

    for criterion in criteria:
        prompt = f"""Rate this output on {criterion} (1-10):

Output: {output}

Score (just the number):"""

        score = int(llm(prompt))
        scores[criterion] = score

    scores["average"] = sum(scores.values()) / len(scores)
    return scores


# Example
quality = evaluate_quality(
    output="Python is a programming language...",
    criteria=["accuracy", "clarity", "completeness", "conciseness"]
)

print(quality)
# {"accuracy": 9, "clarity": 8, "completeness": 7, "conciseness": 8, "average": 8.0}
```

### Latency

**Definition:** Time to complete task.

```python
import time

def measure_latency(workflow, task: str, runs: int = 5) -> Dict:
    """Measure workflow latency over multiple runs."""
    latencies = []

    for _ in range(runs):
        start = time.time()
        workflow.execute(task)
        latency = time.time() - start
        latencies.append(latency)

    return {
        "mean": sum(latencies) / len(latencies),
        "min": min(latencies),
        "max": max(latencies),
        "p50": sorted(latencies)[len(latencies) // 2],
        "p95": sorted(latencies)[int(len(latencies) * 0.95)]
    }


# Example
latency = measure_latency(workflow, "Summarize this document")
print(f"Mean latency: {latency['mean']:.2f}s")
print(f"P95 latency: {latency['p95']:.2f}s")
```

### Cost

**Definition:** Tokens used, API calls made.

```python
class CostTracker:
    """Track token usage and API costs."""

    PRICING = {
        "claude-sonnet-4-5": {"input": 0.003, "output": 0.015},  # per 1K tokens
        "claude-haiku-3-5": {"input": 0.00025, "output": 0.00125}
    }

    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.api_calls = 0
        self.model = "claude-sonnet-4-5"

    def track_call(self, input_tokens: int, output_tokens: int):
        """Track single API call."""
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.api_calls += 1

    def get_cost(self) -> float:
        """Calculate total cost."""
        pricing = self.PRICING[self.model]

        input_cost = (self.total_input_tokens / 1000) * pricing["input"]
        output_cost = (self.total_output_tokens / 1000) * pricing["output"]

        return input_cost + output_cost

    def get_summary(self) -> Dict:
        """Get usage summary."""
        return {
            "api_calls": self.api_calls,
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_cost_usd": self.get_cost()
        }
```

---

## 2. Benchmarking Strategies

### Component-Level Benchmarking

Test individual workflow components in isolation.

```python
def benchmark_component(component, test_cases: List) -> Dict:
    """Benchmark single component."""
    results = {
        "success_rate": 0,
        "avg_latency": 0,
        "avg_quality": 0,
        "total_cost": 0
    }

    cost_tracker = CostTracker()
    latencies = []
    qualities = []
    successes = 0

    for test in test_cases:
        # Measure latency
        start = time.time()
        output = component.execute(test["input"])
        latencies.append(time.time() - start)

        # Track cost
        cost_tracker.track_call(test["input_tokens"], test["output_tokens"])

        # Measure quality
        quality = evaluate_quality(output, ["accuracy", "relevance"])
        qualities.append(quality["average"])

        # Check success
        if validate(output, test["expected"]):
            successes += 1

    results["success_rate"] = successes / len(test_cases)
    results["avg_latency"] = sum(latencies) / len(latencies)
    results["avg_quality"] = sum(qualities) / len(qualities)
    results["total_cost"] = cost_tracker.get_cost()

    return results
```

### End-to-End Benchmarking

Test complete workflows on realistic tasks.

```python
def benchmark_workflow(workflow, benchmark_suite: str) -> Dict:
    """Run comprehensive benchmark suite."""

    # Load benchmark (e.g., MMLU, GSM8K, custom)
    test_cases = load_benchmark(benchmark_suite)

    results = {
        "benchmark": benchmark_suite,
        "total_cases": len(test_cases),
        "results_by_category": {}
    }

    # Group by category
    categories = group_by_category(test_cases)

    for category, cases in categories.items():
        category_results = benchmark_component(workflow, cases)
        results["results_by_category"][category] = category_results

    # Overall metrics
    results["overall"] = aggregate_results(results["results_by_category"])

    return results
```

### Comparative Benchmarking

Compare different workflows or pattern choices.

```python
def compare_workflows(workflows: Dict[str, Workflow], test_cases: List) -> pd.DataFrame:
    """Compare multiple workflows side-by-side."""
    import pandas as pd

    results = []

    for name, workflow in workflows.items():
        metrics = benchmark_component(workflow, test_cases)
        metrics["workflow"] = name
        results.append(metrics)

    df = pd.DataFrame(results)
    return df.set_index("workflow")


# Example
workflows = {
    "single_prompt": SinglePromptWorkflow(),
    "prompt_chain": PromptChainWorkflow(),
    "pec_pattern": PECWorkflow()
}

comparison = compare_workflows(workflows, test_cases)
print(comparison)

#                  success_rate  avg_latency  avg_quality  total_cost
# single_prompt           0.75         1.2s         7.2       $0.05
# prompt_chain            0.85         2.5s         8.1       $0.12
# pec_pattern             0.92         3.8s         8.7       $0.18
```

---

## 3. A/B Testing

### Setting Up A/B Tests

```python
import random

class ABTest:
    """A/B test two workflows."""

    def __init__(self, workflow_a, workflow_b, split: float = 0.5):
        self.workflow_a = workflow_a
        self.workflow_b = workflow_b
        self.split = split
        self.results_a = []
        self.results_b = []

    def execute(self, task: str) -> str:
        """Route to A or B randomly."""
        if random.random() < self.split:
            # Variant A
            result = self.workflow_a.execute(task)
            self.results_a.append(result)
            return result
        else:
            # Variant B
            result = self.workflow_b.execute(task)
            self.results_b.append(result)
            return result

    def analyze(self) -> Dict:
        """Analyze A/B test results."""
        return {
            "variant_a": {
                "n": len(self.results_a),
                "avg_quality": avg_quality(self.results_a)
            },
            "variant_b": {
                "n": len(self.results_b),
                "avg_quality": avg_quality(self.results_b)
            }
        }


# Usage
ab_test = ABTest(
    workflow_a=ChainOfThoughtWorkflow(),
    workflow_b=TreeOfThoughtsWorkflow(),
    split=0.5
)

# Run test
for task in production_tasks:
    ab_test.execute(task)

# Analyze after N samples
if len(ab_test.results_a) >= 100 and len(ab_test.results_b) >= 100:
    analysis = ab_test.analyze()
    print(analysis)
```

---

## 4. Quality Assurance Practices

### Regression Testing

```python
class RegressionTestSuite:
    """Ensure changes don't break existing functionality."""

    def __init__(self, golden_set_path: str):
        self.golden_set = load_json(golden_set_path)

    def run(self, workflow) -> Dict:
        """Run regression tests."""
        failures = []

        for test in self.golden_set:
            output = workflow.execute(test["input"])

            if not matches_expected(output, test["expected_output"]):
                failures.append({
                    "test": test["name"],
                    "expected": test["expected_output"],
                    "actual": output
                })

        return {
            "total": len(self.golden_set),
            "passed": len(self.golden_set) - len(failures),
            "failed": len(failures),
            "failures": failures
        }
```

### Continuous Evaluation

```python
class ContinuousEvaluator:
    """Monitor production workflow performance."""

    def __init__(self, workflow):
        self.workflow = workflow
        self.metrics_buffer = []

    def execute_with_monitoring(self, task: str) -> str:
        """Execute and collect metrics."""
        start = time.time()

        output = self.workflow.execute(task)

        metrics = {
            "timestamp": datetime.now(),
            "task": task[:100],  # truncate
            "latency": time.time() - start,
            "output_length": len(output),
            "success": validate_output(output)
        }

        self.metrics_buffer.append(metrics)

        # Flush metrics periodically
        if len(self.metrics_buffer) >= 100:
            self.flush_metrics()

        return output

    def flush_metrics(self):
        """Send metrics to monitoring system."""
        # Send to Datadog, CloudWatch, etc.
        send_to_monitoring(self.metrics_buffer)
        self.metrics_buffer = []

    def get_recent_stats(self, window_minutes: int = 60) -> Dict:
        """Get recent performance stats."""
        cutoff = datetime.now() - timedelta(minutes=window_minutes)
        recent = [m for m in self.metrics_buffer if m["timestamp"] > cutoff]

        return {
            "count": len(recent),
            "success_rate": sum(1 for m in recent if m["success"]) / len(recent),
            "avg_latency": sum(m["latency"] for m in recent) / len(recent)
        }
```

---

## 5. Evaluation Frameworks

### LangSmith Evaluation

```python
from langsmith import Client
from langsmith.evaluation import evaluate

client = Client()

# Define evaluator
def accuracy_evaluator(run, example):
    """Check if output matches expected."""
    prediction = run.outputs["output"]
    reference = example.outputs["expected"]

    return {"score": 1.0 if prediction == reference else 0.0}

# Run evaluation
dataset_name = "my_test_set"
results = evaluate(
    my_workflow.execute,
    data=dataset_name,
    evaluators=[accuracy_evaluator],
    experiment_prefix="workflow-v2"
)

print(results)
```

### Custom Evaluation Pipeline

```python
class EvaluationPipeline:
    """Complete evaluation pipeline."""

    def __init__(self, workflow):
        self.workflow = workflow
        self.evaluators = []

    def add_evaluator(self, name: str, evaluator_fn):
        """Add evaluation function."""
        self.evaluators.append({"name": name, "fn": evaluator_fn})

    def evaluate(self, test_cases: List) -> Dict:
        """Run full evaluation."""
        results = {
            "test_cases": len(test_cases),
            "evaluators": {},
            "per_case_results": []
        }

        for test in test_cases:
            # Execute workflow
            output = self.workflow.execute(test["input"])

            case_result = {"input": test["input"], "output": output, "scores": {}}

            # Run all evaluators
            for evaluator in self.evaluators:
                score = evaluator["fn"](output, test)
                case_result["scores"][evaluator["name"]] = score

            results["per_case_results"].append(case_result)

        # Aggregate scores
        for evaluator in self.evaluators:
            scores = [c["scores"][evaluator["name"]] for c in results["per_case_results"]]
            results["evaluators"][evaluator["name"]] = {
                "mean": sum(scores) / len(scores),
                "min": min(scores),
                "max": max(scores)
            }

        return results


# Usage
pipeline = EvaluationPipeline(my_workflow)
pipeline.add_evaluator("accuracy", accuracy_check)
pipeline.add_evaluator("completeness", completeness_check)
pipeline.add_evaluator("safety", safety_check)

results = pipeline.evaluate(test_cases)
print(f"Accuracy: {results['evaluators']['accuracy']['mean']:.2f}")
```

---

## Summary

**Key evaluation practices:**
1. **Track multiple metrics:** Success rate, quality, latency, cost
2. **Benchmark systematically:** Component-level and end-to-end
3. **A/B test changes:** Data-driven improvements
4. **Automate QA:** Regression tests, continuous monitoring
5. **Use eval frameworks:** LangSmith, custom pipelines

**Remember:** What gets measured gets improved.

---

## References

1. LangSmith. *Evaluation.* https://docs.smith.langchain.com/evaluation
2. OpenAI. *Evals Framework.* https://github.com/openai/evals
3. HuggingFace. *Evaluate Library.* https://huggingface.co/docs/evaluate

---

*Section draft: 2025-10-19*
*Word count: ~1,800 words*
*Status: Ready for integration*
