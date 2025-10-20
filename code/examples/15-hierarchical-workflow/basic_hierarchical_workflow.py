#!/usr/bin/env python3
"""
Basic Hierarchical Workflow example.

Demonstrates multi-level orchestration with root
orchestrator, sub-orchestrators, and worker agents
for complex task decomposition.
"""

import sys
import os
from typing import List, Dict, Any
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
    """Leaf-level task executor."""

    def __init__(self, name: str, specialty: str):
        self.name = name
        self.specialty = specialty
        self.client = create_client()

    def execute(self, task: str) -> str:
        """Execute assigned task."""
        print(
            f"  [Worker: {self.name}] Executing: "
            f"{task[:50]}..."
        )

        prompt = f"""You are a {self.specialty}.
Complete this specific task:

Task: {task}

Provide a brief response describing what you did:"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=300
        )

        result = response.strip()
        print(
            f"  [Worker: {self.name}] Completed: "
            f"{result[:60]}..."
        )

        return result


class SubOrchestrator:
    """Mid-level manager of workers."""

    def __init__(self, name: str, domain: str):
        self.name = name
        self.domain = domain
        self.client = create_client()
        self.workers: List[Worker] = []

    def add_worker(self, worker: Worker):
        """Add worker to team."""
        self.workers.append(worker)

    def delegate(self, task: str) -> Dict[str, str]:
        """Decompose task and delegate to workers."""
        print(
            f"\n[Sub-Orchestrator: {self.name}] "
            f"Delegating {self.domain} task..."
        )
        print(f"  Task: {task[:60]}...")

        # Decompose into subtasks
        worker_list = ", ".join(
            [w.specialty for w in self.workers]
        )

        prompt = f"""Break down this {self.domain} task
into specific subtasks for these roles: {worker_list}

Task: {task}

For each role, provide ONE specific subtask.
Format:
- [role]: subtask description"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=400
        )

        print(
            f"[Sub-Orchestrator: {self.name}] "
            f"Decomposed into subtasks"
        )

        # Parse subtasks (simplified)
        subtasks = self._parse_subtasks(response)

        # Assign to workers
        results = {}
        for worker in self.workers:
            # Try to find matching subtask
            subtask = self._find_subtask_for_worker(
                worker,
                subtasks
            )

            if subtask:
                result = worker.execute(subtask)
                results[worker.name] = result
            else:
                # Default task if parsing fails
                result = worker.execute(
                    f"Complete {self.domain} work "
                    f"for: {task[:40]}"
                )
                results[worker.name] = result

        return results

    def _parse_subtasks(self, text: str) -> List[str]:
        """Parse subtask assignments."""
        # Simple parsing - split by lines starting with -
        lines = text.strip().split('\n')
        subtasks = []
        for line in lines:
            line = line.strip()
            if line.startswith('-') or line.startswith('*'):
                # Remove bullet point and role prefix
                task = line.lstrip('-*').strip()
                if ':' in task:
                    task = task.split(':', 1)[1].strip()
                if task:
                    subtasks.append(task)
        return subtasks

    def _find_subtask_for_worker(
        self,
        worker: Worker,
        subtasks: List[str]
    ) -> str:
        """Find best matching subtask for worker."""
        # Simple approach: return subtasks in order
        if subtasks:
            return subtasks.pop(0)
        return ""


class RootOrchestrator:
    """Top-level orchestrator managing sub-orchs."""

    def __init__(self):
        self.client = create_client()
        self.sub_orchestrators: List[SubOrchestrator] = []

    def add_sub_orchestrator(
        self,
        orchestrator: SubOrchestrator
    ):
        """Add sub-orchestrator."""
        self.sub_orchestrators.append(orchestrator)

    def execute(self, goal: str) -> Dict[str, Any]:
        """Execute hierarchical workflow."""
        print("=" * 70)
        print("ROOT ORCHESTRATOR: Starting workflow")
        print("=" * 70)
        print(f"Goal: {goal}")

        # Top-level decomposition
        domains = ", ".join(
            [so.domain for so in self.sub_orchestrators]
        )

        prompt = f"""Break down this goal into high-level
tasks for these departments: {domains}

Goal: {goal}

For each department, provide ONE main task.
Format:
- [department]: task description"""

        print("\n[Root] Decomposing into department tasks")

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=400
        )

        tasks = self._parse_tasks(response)

        print(f"[Root] Created {len(tasks)} "
              f"department tasks")

        # Delegate to sub-orchestrators
        all_results = {}
        for sub_orch in self.sub_orchestrators:
            # Find matching task
            task = self._find_task_for_suborchestrator(
                sub_orch,
                tasks
            )

            if task:
                results = sub_orch.delegate(task)
                all_results[sub_orch.name] = results
            else:
                # Default task if parsing fails
                default_task = (
                    f"Handle {sub_orch.domain} aspects "
                    f"of: {goal[:40]}"
                )
                results = sub_orch.delegate(default_task)
                all_results[sub_orch.name] = results

        # Aggregate results
        return self._aggregate(all_results, goal)

    def _parse_tasks(self, text: str) -> List[str]:
        """Parse department tasks."""
        lines = text.strip().split('\n')
        tasks = []
        for line in lines:
            line = line.strip()
            if line.startswith('-') or line.startswith('*'):
                task = line.lstrip('-*').strip()
                if ':' in task:
                    task = task.split(':', 1)[1].strip()
                if task:
                    tasks.append(task)
        return tasks

    def _find_task_for_suborchestrator(
        self,
        sub_orch: SubOrchestrator,
        tasks: List[str]
    ) -> str:
        """Find best matching task for sub-orch."""
        if tasks:
            return tasks.pop(0)
        return ""

    def _aggregate(
        self,
        results: Dict[str, Any],
        goal: str
    ) -> Dict[str, Any]:
        """Aggregate results from all levels."""
        print("\n" + "=" * 70)
        print("[Root] Aggregating results from all teams")
        print("=" * 70)

        return {
            "goal": goal,
            "status": "completed",
            "department_results": results
        }


def main():
    """Run hierarchical workflow example."""

    print("\n" + "=" * 70)
    print("Hierarchical Workflow Pattern Demo")
    print("=" * 70)
    print("Building a todo app with multi-team structure")
    print("=" * 70)

    # Create root orchestrator
    root = RootOrchestrator()

    # Engineering sub-orchestrator
    print("\n[Setup] Creating Engineering team...")
    engineering = SubOrchestrator(
        "Engineering",
        "engineering"
    )
    engineering.add_worker(
        Worker("Backend Dev", "backend developer")
    )
    engineering.add_worker(
        Worker("Frontend Dev", "frontend developer")
    )

    # Design sub-orchestrator
    print("[Setup] Creating Design team...")
    design = SubOrchestrator("Design", "design")
    design.add_worker(
        Worker("UX Designer", "UX designer")
    )
    design.add_worker(
        Worker("UI Designer", "UI/visual designer")
    )

    # Add sub-orchestrators to root
    root.add_sub_orchestrator(engineering)
    root.add_sub_orchestrator(design)

    # Execute hierarchical workflow
    result = root.execute(
        "Build a modern todo app with clean UI and "
        "real-time sync"
    )

    # Display final results
    print("\n" + "=" * 70)
    print("FINAL RESULTS")
    print("=" * 70)
    print(f"Goal: {result['goal']}")
    print(f"Status: {result['status']}")
    print("\nDepartment Results:")

    for dept, workers in (
        result['department_results'].items()
    ):
        print(f"\n{dept}:")
        for worker, output in workers.items():
            print(f"  - {worker}: {output[:60]}...")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print("Hierarchical workflow enables:")
    print("1. Multi-level task decomposition")
    print("2. Domain-specific specialization")
    print("3. Scalable team structures")
    print("4. Clear separation of concerns")
    print("=" * 70)


if __name__ == "__main__":
    main()
