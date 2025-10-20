#!/usr/bin/env python3
"""
Basic Orchestrator-Worker pattern example.

Demonstrates how to decompose complex tasks and delegate
to specialized workers.
"""

import sys
import os
from typing import Dict, List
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


class Worker:
    """Specialized worker agent."""

    def __init__(self, name: str, expertise: str):
        self.name = name
        self.expertise = expertise
        self.client = create_client()

    def execute(self, subtask: str) -> str:
        """Execute assigned subtask."""
        prompt = f"""You are a {self.expertise} specialist.

Task: {subtask}

Provide your expert analysis/output:"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=500
        )

        return response


class Orchestrator:
    """Central coordinator for multi-agent workflow."""

    def __init__(self):
        self.client = create_client()
        self.workers: Dict[str, Worker] = {}

    def register_worker(
        self,
        name: str,
        expertise: str
    ):
        """Register a specialized worker."""
        self.workers[name] = Worker(name, expertise)
        return self

    def delegate_task(self, task: str) -> Dict:
        """Orchestrate task completion."""
        print(f"Orchestrator: Decomposing task...")
        subtasks = self._decompose_task(task)

        print(f"Orchestrator: Found {len(subtasks)} "
              f"subtasks\n")

        # Assign to workers
        results = {}
        for subtask_name, subtask_desc in subtasks.items():
            worker = self._select_worker(subtask_desc)
            print(f"Delegating to {worker.name}:")
            print(f"  {subtask_desc}")
            result = worker.execute(subtask_desc)
            results[subtask_name] = result
            print(f"  [Complete]\n")

        # Synthesize
        print("Orchestrator: Synthesizing results...")
        final_output = self._synthesize_results(
            task,
            results
        )

        return {
            'output': final_output,
            'subtasks': subtasks,
            'worker_outputs': results
        }

    def _decompose_task(self, task: str) -> Dict[str, str]:
        """Break task into subtasks."""
        prompt = f"""Break this task into 2-4 specialized
subtasks:

Task: {task}

Format (one per line):
SUBTASK_1: [description]
SUBTASK_2: [description]
..."""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=300
        )

        # Parse subtasks
        subtasks = {}
        for line in response.strip().split('\n'):
            if line.startswith('SUBTASK_'):
                parts = line.split(':', 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()
                    subtasks[key] = value

        return subtasks

    def _select_worker(
        self,
        subtask: str
    ) -> Worker:
        """Select best worker for subtask."""
        # Simple keyword matching
        for worker in self.workers.values():
            expertise_words = worker.expertise.lower()
            expertise_words = expertise_words.split()
            for word in expertise_words:
                if word in subtask.lower():
                    return worker

        # Default: return first worker
        return list(self.workers.values())[0]

    def _synthesize_results(
        self,
        original_task: str,
        results: Dict
    ) -> str:
        """Combine worker outputs into final result."""
        results_text = "\n\n".join([
            f"{key}:\n{value}"
            for key, value in results.items()
        ])

        prompt = f"""Original task: {original_task}

Worker results:
{results_text}

Synthesize into coherent final output:"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=1000
        )

        return response


def main():
    """Run orchestrator-worker example."""

    print("=" * 60)
    print("ORCHESTRATOR-WORKER PATTERN")
    print("=" * 60)
    print()

    # Create orchestrator
    orchestrator = Orchestrator()

    # Register specialist workers
    orchestrator.register_worker(
        "researcher",
        "web search and research"
    )
    orchestrator.register_worker(
        "analyst",
        "data analysis and statistics"
    )
    orchestrator.register_worker(
        "writer",
        "technical writing and documentation"
    )

    print(f"Registered {len(orchestrator.workers)} "
          f"workers:")
    for name, worker in orchestrator.workers.items():
        print(f"  - {name}: {worker.expertise}")
    print()

    # Complex task
    task = ("Research the top 3 emerging AI trends in "
            "2025, analyze their potential market impact, "
            "and write a brief summary report")

    print(f"Task: {task}\n")
    print("-" * 60)
    print()

    # Delegate
    result = orchestrator.delegate_task(task)

    print("=" * 60)
    print("FINAL OUTPUT")
    print("=" * 60)
    print(result['output'])
    print()


if __name__ == "__main__":
    main()
