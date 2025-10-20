"""
Extracted from: Reduce Cost
Original length: 315 lines
Language: python

This is the complete implementation referenced in the guide.
"""

"""
Early Termination for Cost Reduction
Stop iterative refinement as soon as quality threshold is met.
Avoid unnecessary refinement iterations when output is already good enough.
"""
import anthropic
from typing import Dict, Any, Optional, List
from dataclasses import dataclass


@dataclass
class IterationResult:
    """Result from a single iteration."""
    iteration: int
    output: str
    quality_score: int  # 1-10
    cost_usd: float
    meets_threshold: bool
    evaluation_feedback: str


class EarlyTerminationWorkflow:
    """
    Workflow that terminates as soon as quality threshold is met.

    This prevents wasting resources on unnecessary refinement when
    the output is already good enough for the use case.
    """

    def __init__(self, quality_threshold: int = 7, max_iterations: int = 5):
        """
        Initialize workflow.

        Args:
            quality_threshold: Minimum quality score (1-10) to accept
            max_iterations: Maximum refinement iterations
        """
        self.client = anthropic.Anthropic()
        self.quality_threshold = quality_threshold
        self.max_iterations = max_iterations

    def generate(self, task: str, previous_attempt: Optional[str] = None) -> str:
        """
        Generate or refine output.

        Args:
            task: Task description
            previous_attempt: Previous output to refine (if any)

        Returns:
            Generated or refined output
        """
        if previous_attempt is None:
            # Initial generation
            prompt = f"""Complete this task with high quality:

Task: {task}

Provide a thorough, well-structured response."""

        else:
            # Refinement
            prompt = f"""Improve this output for the task:

Task: {task}

Current output:
{previous_attempt}

Generate an improved version with better quality, clarity, and completeness."""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2000,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        return response.content[0].text

    def evaluate(self, task: str, output: str) -> Dict[str, Any]:
        """
        Evaluate output quality.

        In production, this could use:
        - Human evaluators
        - Automated metrics (BLEU, ROUGE, etc.)
        - LLM-as-judge
        - Domain-specific validators

        Args:
            task: Original task
            output: Generated output to evaluate

        Returns:
            Evaluation results with score and feedback
        """
        # Use LLM as judge (fast automated evaluation)
        response = self.client.messages.create(
            model="claude-haiku-3-5",  # Use cheaper model for evaluation
            max_tokens=500,
            messages=[{
                "role": "user",
                "content": f"""Evaluate this output on a scale of 1-10.

Task: {task}

Output to evaluate:
{output}

Provide:
1. Score (1-10)
2. Brief feedback on strengths and weaknesses

Format:
Score: [number]
Feedback: [your feedback]"""
            }]
        )

        eval_text = response.content[0].text

        # Parse score (simplified - in production, use structured output)
        try:
            # Extract score
            if "Score:" in eval_text:
                score_line = [line for line in eval_text.split("\n") if "Score:" in line][0]
                score = int(score_line.split(":")[1].strip().split()[0])
            else:
                score = 5  # Default if parsing fails

            # Extract feedback
            if "Feedback:" in eval_text:
                feedback = eval_text.split("Feedback:")[1].strip()
            else:
                feedback = eval_text

        except:
            score = 5
            feedback = eval_text

        return {
            "score": min(10, max(1, score)),  # Clamp to 1-10
            "feedback": feedback,
            "meets_threshold": score >= self.quality_threshold
        }

    def execute_until_sufficient_quality(self, task: str) -> Dict[str, Any]:
        """
        Execute task with early termination when quality threshold is met.

        This is the key cost optimization: stop as soon as output is
        good enough, rather than always doing max iterations.

        Args:
            task: Task to execute

        Returns:
            Final output and execution metadata
        """
        print("="*70)
        print("EARLY TERMINATION WORKFLOW")
        print("="*70)
        print(f"\nTask: {task}")
        print(f"Quality threshold: {self.quality_threshold}/10")
        print(f"Max iterations: {self.max_iterations}\n")

        output = None
        iteration_history: List[IterationResult] = []
        total_cost = 0.0

        for iteration in range(1, self.max_iterations + 1):
            print(f"\n{'='*70}")
            print(f"Iteration {iteration}/{self.max_iterations}")
            print('='*70)

            # Generate output
            print(f"\nGenerating{'(refining)' if output else ''}...")
            output = self.generate(task, previous_attempt=output)

            print(f"Output length: {len(output)} characters")

            # Evaluate output
            print("\nEvaluating quality...")
            evaluation = self.evaluate(task, output)

            score = evaluation["score"]
            feedback = evaluation["feedback"]
            meets_threshold = evaluation["meets_threshold"]

            # Estimate cost (rough approximation)
            iteration_cost = 0.01  # Simplified
            total_cost += iteration_cost

            # Store iteration result
            iteration_result = IterationResult(
                iteration=iteration,
                output=output,
                quality_score=score,
                cost_usd=iteration_cost,
                meets_threshold=meets_threshold,
                evaluation_feedback=feedback[:100] + "..." if len(feedback) > 100 else feedback
            )
            iteration_history.append(iteration_result)

            # Display evaluation
            print(f"\nQuality Score: {score}/10")
            print(f"Feedback: {feedback[:150]}...")

            # Early termination check
            if meets_threshold:
                print(f"\n✅ QUALITY THRESHOLD MET!")
                print(f"   Terminating early at iteration {iteration}/{self.max_iterations}")
                print(f"   Saved {self.max_iterations - iteration} unnecessary iterations")

                iterations_saved = self.max_iterations - iteration
                cost_saved = iterations_saved * 0.01

                print(f"   Estimated cost saved: ${cost_saved:.4f}")
                break
            else:
                print(f"\n⏭️  Quality below threshold ({score} < {self.quality_threshold})")
                if iteration < self.max_iterations:
                    print(f"   Continuing to iteration {iteration + 1}...")
                else:
                    print(f"   Max iterations reached.")

        # Summary
        print(f"\n{'='*70}")
        print("EXECUTION COMPLETE")
        print('='*70)
        print(f"\nTotal iterations: {len(iteration_history)}")
        print(f"Final quality score: {iteration_history[-1].quality_score}/10")
        print(f"Total cost: ${total_cost:.4f}")

        # Calculate potential waste if we always did max iterations
        if len(iteration_history) < self.max_iterations:
            wasted_iterations = self.max_iterations - len(iteration_history)
            wasted_cost = wasted_iterations * 0.01
            savings_pct = (wasted_cost / (total_cost + wasted_cost)) * 100

            print(f"\nEarly termination savings:")
            print(f"  Iterations saved: {wasted_iterations}")
            print(f"  Cost saved: ${wasted_cost:.4f} ({savings_pct:.1f}% savings)")

        return {
            "final_output": output,
            "final_score": iteration_history[-1].quality_score,
            "iterations_used": len(iteration_history),
            "max_iterations": self.max_iterations,
            "total_cost_usd": total_cost,
            "threshold_met": iteration_history[-1].meets_threshold,
            "iteration_history": iteration_history
        }


# Example usage
if __name__ == "__main__":
    workflow = EarlyTerminationWorkflow(
        quality_threshold=7,
        max_iterations=5
    )

    # Test with a task
    task = """Write a guide on best practices for API design.
    Include sections on REST principles, versioning, error handling,
    and documentation."""

    result = workflow.execute_until_sufficient_quality(task)

    print("\n" + "="*70)
    print("FINAL RESULTS")
    print("="*70)
    print(f"\nThreshold met: {result['threshold_met']}")
    print(f"Iterations used: {result['iterations_used']}/{result['max_iterations']}")
    print(f"Final quality: {result['final_score']}/10")
    print(f"Total cost: ${result['total_cost_usd']:.4f}")

    print("\n\nIteration breakdown:")
    for iteration_result in result['iteration_history']:
        status = "✅" if iteration_result.meets_threshold else "❌"
        print(f"  {status} Iteration {iteration_result.iteration}: "
              f"Score {iteration_result.quality_score}/10 "
              f"(${iteration_result.cost_usd:.4f})")

    print("\n\nFinal output preview:")
    print(result['final_output'][:300] + "...")

    print("\n" + "="*70)
    print("KEY INSIGHTS")
    print("="*70)
    print("""
Early Termination Benefits:
• Cost savings: Stop refining when quality is sufficient
• Latency reduction: Fewer iterations = faster completion
• Resource efficiency: Don't waste compute on marginal improvements

When to Use:
• Iterative refinement workflows (Reflexion, PEC)
• Content generation with quality thresholds
• Multi-attempt generation (Self-Consistency variants)
• Development/testing with "good enough" criteria

Best Practices:
• Set realistic thresholds (7/10 often sufficient vs perfect 10/10)
• Use cheap evaluation (Haiku as judge, automated metrics)
• Track savings to demonstrate value
• A/B test thresholds to find optimal quality/cost tradeoff

Typical Savings:
• 30-50% cost reduction in iterative workflows
• 40-60% latency improvement when terminating early
    """)