"""
Extracted from: Reduce Cost
Original length: 294 lines
Language: python

This is the complete implementation referenced in the guide.
"""

"""
Smart Model Routing for Cost Optimization
Route tasks to appropriate models based on complexity.
Use cheaper models for simple tasks, expensive models only when needed.
"""
import anthropic
from typing import Literal, Dict, Any
from dataclasses import dataclass


@dataclass
class ModelConfig:
    """Configuration for a model including pricing."""
    name: str
    input_cost_per_1m: float  # Cost per 1M input tokens
    output_cost_per_1m: float  # Cost per 1M output tokens
    speed_category: str  # "fast", "medium", "slow"
    capability_score: int  # 1-10 capability rating


# Model configurations (example pricing)
MODELS = {
    "haiku": ModelConfig(
        name="claude-haiku-3-5",
        input_cost_per_1m=0.80,
        output_cost_per_1m=4.00,
        speed_category="fast",
        capability_score=6
    ),
    "sonnet": ModelConfig(
        name="claude-sonnet-4-5",
        input_cost_per_1m=3.00,
        output_cost_per_1m=15.00,
        speed_category="medium",
        capability_score=9
    ),
    "opus": ModelConfig(
        name="claude-opus-4",
        input_cost_per_1m=15.00,
        output_cost_per_1m=75.00,
        speed_category="slow",
        capability_score=10
    )
}


class SmartModelRouter:
    """Route tasks to appropriate models based on complexity analysis."""

    def __init__(self):
        self.client = anthropic.Anthropic()
        self.routing_stats = {
            "haiku": 0,
            "sonnet": 0,
            "opus": 0,
            "total_cost": 0.0
        }

    def classify_complexity(self, task: str) -> Literal["simple", "medium", "complex"]:
        """
        Classify task complexity using heuristics or a classifier model.

        Args:
            task: Task description

        Returns:
            Complexity level
        """
        # Simple heuristics (in production, use a trained classifier)

        # Check for complexity indicators
        complex_keywords = [
            "analyze", "compare", "evaluate", "design", "architect",
            "optimize", "debug", "refactor", "prove", "derive"
        ]

        simple_keywords = [
            "list", "what is", "define", "summarize", "extract"
        ]

        task_lower = task.lower()

        # Count indicators
        complex_count = sum(1 for kw in complex_keywords if kw in task_lower)
        simple_count = sum(1 for kw in simple_keywords if kw in task_lower)

        # Length-based heuristic
        if len(task) > 500:
            complexity_points = 2
        elif len(task) > 200:
            complexity_points = 1
        else:
            complexity_points = 0

        # Decision logic
        total_complexity = complexity_points + complex_count - simple_count

        if total_complexity <= 0:
            return "simple"
        elif total_complexity <= 2:
            return "medium"
        else:
            return "complex"

    def estimate_cost(
        self,
        model_key: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """
        Estimate cost for a model call.

        Args:
            model_key: Model identifier (haiku/sonnet/opus)
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens

        Returns:
            Estimated cost in USD
        """
        model = MODELS[model_key]

        input_cost = (input_tokens / 1_000_000) * model.input_cost_per_1m
        output_cost = (output_tokens / 1_000_000) * model.output_cost_per_1m

        return input_cost + output_cost

    def smart_model_selection(
        self,
        task: str,
        force_complexity: str = None
    ) -> str:
        """
        Route to appropriate model based on task complexity.

        Args:
            task: Task to execute
            force_complexity: Override complexity detection

        Returns:
            Model response
        """
        # Classify complexity
        if force_complexity:
            complexity = force_complexity
            print(f"Complexity: {complexity} (forced)")
        else:
            complexity = self.classify_complexity(task)
            print(f"Complexity: {complexity} (auto-detected)")

        # Select model
        if complexity == "simple":
            model_key = "haiku"
            max_tokens = 500
        elif complexity == "medium":
            model_key = "sonnet"
            max_tokens = 1500
        else:  # complex
            model_key = "opus"
            max_tokens = 3000

        model = MODELS[model_key]
        self.routing_stats[model_key] += 1

        print(f"Routing to: {model.name}")
        print(f"Speed: {model.speed_category} | Capability: {model.capability_score}/10")

        # Estimate cost before calling
        estimated_input_tokens = len(task) // 4
        estimated_output_tokens = max_tokens // 2

        estimated_cost = self.estimate_cost(
            model_key,
            estimated_input_tokens,
            estimated_output_tokens
        )

        print(f"Estimated cost: ${estimated_cost:.6f}\n")

        # Make API call
        response = self.client.messages.create(
            model=model.name,
            max_tokens=max_tokens,
            messages=[{
                "role": "user",
                "content": task
            }]
        )

        # Calculate actual cost
        actual_cost = self.estimate_cost(
            model_key,
            response.usage.input_tokens,
            response.usage.output_tokens
        )

        self.routing_stats["total_cost"] += actual_cost

        print(f"Actual cost: ${actual_cost:.6f}")
        print(f"Tokens used: {response.usage.input_tokens} in, "
              f"{response.usage.output_tokens} out\n")

        return response.content[0].text

    def get_stats(self) -> Dict[str, Any]:
        """Get routing statistics."""
        total_requests = sum(
            self.routing_stats[k]
            for k in ["haiku", "sonnet", "opus"]
        )

        return {
            "total_requests": total_requests,
            "haiku_count": self.routing_stats["haiku"],
            "sonnet_count": self.routing_stats["sonnet"],
            "opus_count": self.routing_stats["opus"],
            "total_cost_usd": self.routing_stats["total_cost"]
        }

    def print_stats(self):
        """Print routing statistics."""
        stats = self.get_stats()

        print("\n" + "="*70)
        print("MODEL ROUTING STATISTICS")
        print("="*70)
        print(f"Total Requests:     {stats['total_requests']}")
        print(f"  Haiku (simple):   {stats['haiku_count']}")
        print(f"  Sonnet (medium):  {stats['sonnet_count']}")
        print(f"  Opus (complex):   {stats['opus_count']}")
        print(f"\nTotal Cost:         ${stats['total_cost_usd']:.4f}")

        # Calculate what cost would be if all used Opus
        if stats['total_requests'] > 0:
            avg_cost = stats['total_cost_usd'] / stats['total_requests']
            opus_cost_estimate = stats['total_requests'] * avg_cost * 5

            savings = opus_cost_estimate - stats['total_cost_usd']
            savings_pct = (savings / opus_cost_estimate * 100) if opus_cost_estimate > 0 else 0

            print(f"Estimated Savings:  ${savings:.4f} ({savings_pct:.1f}% vs all Opus)")

        print("="*70)


# Example usage
if __name__ == "__main__":
    router = SmartModelRouter()

    print("="*70)
    print("SMART MODEL ROUTING DEMONSTRATION")
    print("="*70 + "\n")

    # Test tasks with different complexity levels
    tasks = [
        ("What is Python?", None),  # Simple
        ("List 3 benefits of microservices.", None),  # Simple
        ("Explain the differences between REST and GraphQL APIs.", None),  # Medium
        ("Design a scalable architecture for a real-time chat application.", None),  # Complex
        ("What is 2+2?", None),  # Simple
    ]

    for i, (task, complexity) in enumerate(tasks, 1):
        print(f"\n{'='*70}")
        print(f"Task {i}: {task}")
        print('='*70 + "\n")

        response = router.smart_model_selection(task, complexity)

        print(f"Response preview: {response[:150]}...\n")

    # Print final statistics
    router.print_stats()

    print("\n" + "="*70)
    print("KEY INSIGHTS")
    print("="*70)
    print("""
Model Routing Benefits:
• Cost: Use cheap models for simple tasks (Haiku: $0.80/1M vs Opus: $15/1M)
• Speed: Fast models for simple tasks reduce latency
• Quality: Complex tasks get most capable model

Routing Strategies:
• Keyword-based: Detect complexity from task keywords
• Classifier: Train ML model to predict task complexity
• Hybrid: Start with cheap model, escalate if needed
• User-specified: Let users choose speed vs quality tradeoff

Typical Savings:
• 60-80% cost reduction vs always using most capable model
• 2-3x speedup for simple tasks using fast models
    """)