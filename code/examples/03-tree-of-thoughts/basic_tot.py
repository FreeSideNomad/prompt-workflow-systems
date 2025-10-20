#!/usr/bin/env python3
"""
Basic Tree-of-Thoughts (ToT) example.

Demonstrates how to explore multiple reasoning paths
using beam search for a creative writing task.
"""

import sys
import os
from typing import List, Tuple
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../..", ".env")
)

from common import create_client


class TreeOfThoughts:
    """Simple ToT implementation with beam search."""

    def __init__(
        self,
        branching_factor: int = 3,
        beam_width: int = 2,
        max_depth: int = 3
    ):
        """
        Initialize ToT solver.

        Args:
            branching_factor: Options to generate
            beam_width: Best paths to keep
            max_depth: Maximum tree depth
        """
        self.k = branching_factor
        self.b = beam_width
        self.max_depth = max_depth
        self.client = create_client()

    def solve(self, problem: str) -> dict:
        """
        Solve problem using Tree-of-Thoughts.

        Args:
            problem: The problem to solve

        Returns:
            dict with solution and metadata
        """
        print(f"Starting ToT with k={self.k}, "
              f"b={self.b}, depth={self.max_depth}")
        print("=" * 70)

        # Initialize with problem as root
        current_beam = [(problem, 0.0, [problem])]
        nodes_explored = 1

        for depth in range(1, self.max_depth + 1):
            print(f"\n--- Depth {depth} ---")
            next_beam = []

            for state, score, path in current_beam:
                # Generate k candidate next steps
                candidates = self._generate_thoughts(
                    state, depth
                )
                nodes_explored += len(candidates)

                # Evaluate each candidate
                evaluated = self._evaluate_thoughts(
                    candidates
                )

                # Add to next beam
                for thought, thought_score in evaluated:
                    new_path = path + [thought]
                    next_beam.append(
                        (thought, thought_score, new_path)
                    )

            # Keep top b thoughts (beam search)
            next_beam.sort(key=lambda x: x[1], reverse=True)
            current_beam = next_beam[:self.b]

            # Show current beam
            for i, (state, sc, _) in enumerate(
                current_beam, 1
            ):
                print(f"\nBeam {i} (score: {sc:.1f}):")
                print(f"  {state[:60]}...")

        # Return best path
        best_state, best_score, best_path = current_beam[0]
        return {
            'solution': best_state,
            'score': best_score,
            'path': best_path,
            'nodes_explored': nodes_explored
        }

    def _generate_thoughts(
        self, state: str, depth: int
    ) -> List[str]:
        """Generate k candidate thoughts."""
        prompt = f"""Current state:
{state}

Generate {self.k} different next steps to continue
this story. Each should be 1-2 sentences.

Provide exactly {self.k} options, numbered 1-{self.k}:
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.8,
            max_tokens=512
        )

        # Parse numbered options
        thoughts = []
        for line in response.split('\n'):
            line = line.strip()
            if line and line[0].isdigit():
                # Remove number prefix
                thought = line.split('.', 1)[-1].strip()
                if thought:
                    thoughts.append(thought)

        return thoughts[:self.k]

    def _evaluate_thoughts(
        self, thoughts: List[str]
    ) -> List[Tuple[str, float]]:
        """Evaluate and score thoughts."""
        if not thoughts:
            return []

        prompt = f"""Rate these story continuations on
coherence, interest, and flow (1-10 scale).

Continuations:
"""
        for i, thought in enumerate(thoughts, 1):
            prompt += f"{i}. {thought}\n"

        prompt += """
Provide scores as:
1: [score]
2: [score]
etc.
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.0,
            max_tokens=256
        )

        # Parse scores
        scores = []
        for line in response.split('\n'):
            if ':' in line:
                try:
                    parts = line.split(':')
                    score_part = parts[-1].strip()
                    score = float(
                        score_part.split()[0]
                    )
                    scores.append(score)
                except:
                    scores.append(5.0)

        # Ensure we have scores for all thoughts
        while len(scores) < len(thoughts):
            scores.append(5.0)

        return list(zip(thoughts, scores[:len(thoughts)]))


def main():
    """Run ToT example."""

    problem = """Write a 3-part micro-story about
a robot learning to paint. Start: 'Unit-7 picked
up the brush for the first time.'"""

    print("=" * 70)
    print("TREE-OF-THOUGHTS EXAMPLE")
    print("=" * 70)
    print(f"\nTask: {problem}\n")

    tot = TreeOfThoughts(
        branching_factor=3,
        beam_width=2,
        max_depth=3
    )

    result = tot.solve(problem)

    print("\n" + "=" * 70)
    print("FINAL RESULT")
    print("=" * 70)
    print(f"\nBest Solution (score: {result['score']:.1f}):")
    print("-" * 70)
    print(result['solution'])
    print("\n" + "-" * 70)
    print(f"Nodes explored: {result['nodes_explored']}")

    print("\n" + "=" * 70)
    print("COMPLETE PATH")
    print("=" * 70)
    for i, step in enumerate(result['path']):
        print(f"\nStep {i}:")
        print(step)


if __name__ == "__main__":
    main()
