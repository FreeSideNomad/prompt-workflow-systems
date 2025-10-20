"""
Core compositional workflow framework.

Provides primitives for building composable AI workflows:
- sequence(): Execute steps in order
- parallel(): Execute steps concurrently
- nest(): Embed workflows within workflows
"""

from typing import (
    Callable,
    Any,
    List,
    Dict,
    Optional,
    Union
)
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor
from enum import Enum


class StepType(Enum):
    """Type of workflow step."""
    ATOMIC = "atomic"
    SEQUENCE = "sequence"
    PARALLEL = "parallel"
    NESTED = "nested"


@dataclass
class Step:
    """
    A single step in a workflow.

    Can be atomic (function) or composite (nested).
    """
    name: str
    step_type: StepType
    fn: Optional[Callable[[Any], Any]] = None
    steps: Optional[List["Step"]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def execute(self, input_data: Any) -> Any:
        """Execute this step with given input."""
        if self.step_type == StepType.ATOMIC:
            if self.fn is None:
                raise ValueError(
                    f"Atomic step '{self.name}' missing fn"
                )
            return self.fn(input_data)

        elif self.step_type == StepType.SEQUENCE:
            result = input_data
            for step in self.steps or []:
                result = step.execute(result)
            return result

        elif self.step_type == StepType.PARALLEL:
            with ThreadPoolExecutor() as executor:
                futures = [
                    executor.submit(step.execute, input_data)
                    for step in (self.steps or [])
                ]
                results = [f.result() for f in futures]
            return results

        elif self.step_type == StepType.NESTED:
            # Nested workflows get entire input
            result = input_data
            for step in self.steps or []:
                result = step.execute(result)
            return result

        raise ValueError(f"Unknown step type: {self.step_type}")


@dataclass
class Workflow:
    """
    A composable workflow.

    Can contain atomic steps, sequences, parallel
    branches, or nested sub-workflows.
    """
    name: str
    root_step: Step
    description: str = ""

    def run(self, input_data: Any = None) -> Any:
        """Execute the workflow."""
        return self.root_step.execute(input_data)

    def visualize(self, indent: int = 0) -> str:
        """Generate text visualization of workflow."""
        lines = []
        prefix = "  " * indent

        lines.append(f"{prefix}Workflow: {self.name}")
        if self.description:
            lines.append(
                f"{prefix}  Description: {self.description}"
            )

        lines.append(self._visualize_step(
            self.root_step, indent + 1
        ))

        return "\n".join(lines)

    def _visualize_step(
        self,
        step: Step,
        indent: int
    ) -> str:
        """Recursively visualize a step."""
        lines = []
        prefix = "  " * indent

        if step.step_type == StepType.ATOMIC:
            lines.append(f"{prefix}[{step.name}]")

        elif step.step_type == StepType.SEQUENCE:
            lines.append(f"{prefix}Sequence:")
            for s in (step.steps or []):
                lines.append(
                    self._visualize_step(s, indent + 1)
                )

        elif step.step_type == StepType.PARALLEL:
            lines.append(f"{prefix}Parallel:")
            for s in (step.steps or []):
                lines.append(
                    self._visualize_step(s, indent + 1)
                )

        elif step.step_type == StepType.NESTED:
            lines.append(f"{prefix}Nested '{step.name}':")
            for s in (step.steps or []):
                lines.append(
                    self._visualize_step(s, indent + 1)
                )

        return "\n".join(lines)


def sequence(*steps: Union[Step, Callable]) -> Step:
    """
    Create a sequential composition of steps.

    Steps execute in order, each receiving the output
    of the previous step.

    Args:
        *steps: Steps or functions to execute in sequence

    Returns:
        Composite Step representing the sequence

    Example:
        >>> seq = sequence(
        ...     lambda x: x + 1,
        ...     lambda x: x * 2,
        ...     lambda x: x - 3
        ... )
        >>> seq.execute(5)  # ((5+1)*2)-3 = 9
        9
    """
    step_list = []

    for i, s in enumerate(steps):
        if isinstance(s, Step):
            step_list.append(s)
        elif callable(s):
            step_list.append(Step(
                name=f"step_{i}",
                step_type=StepType.ATOMIC,
                fn=s
            ))
        else:
            raise TypeError(
                f"Expected Step or callable, got {type(s)}"
            )

    return Step(
        name="sequence",
        step_type=StepType.SEQUENCE,
        steps=step_list
    )


def parallel(*steps: Union[Step, Callable]) -> Step:
    """
    Create a parallel composition of steps.

    All steps execute concurrently with the same input.
    Returns a list of results.

    Args:
        *steps: Steps or functions to run in parallel

    Returns:
        Composite Step representing parallel execution

    Example:
        >>> par = parallel(
        ...     lambda x: x + 1,
        ...     lambda x: x * 2,
        ...     lambda x: x - 3
        ... )
        >>> par.execute(5)  # [6, 10, 2]
        [6, 10, 2]
    """
    step_list = []

    for i, s in enumerate(steps):
        if isinstance(s, Step):
            step_list.append(s)
        elif callable(s):
            step_list.append(Step(
                name=f"parallel_{i}",
                step_type=StepType.ATOMIC,
                fn=s
            ))
        else:
            raise TypeError(
                f"Expected Step or callable, got {type(s)}"
            )

    return Step(
        name="parallel",
        step_type=StepType.PARALLEL,
        steps=step_list
    )


def nest(name: str, *steps: Union[Step, Callable]) -> Step:
    """
    Create a nested sub-workflow.

    Useful for organizing complex workflows into
    logical units that can be reused.

    Args:
        name: Name for this nested workflow
        *steps: Steps to include in nested workflow

    Returns:
        Composite Step representing nested workflow

    Example:
        >>> preprocessing = nest(
        ...     "preprocessing",
        ...     lambda x: x.strip(),
        ...     lambda x: x.lower()
        ... )
        >>> main = sequence(
        ...     preprocessing,
        ...     lambda x: x.split()
        ... )
        >>> main.execute("  HELLO WORLD  ")
        ['hello', 'world']
    """
    step_list = []

    for i, s in enumerate(steps):
        if isinstance(s, Step):
            step_list.append(s)
        elif callable(s):
            step_list.append(Step(
                name=f"{name}_{i}",
                step_type=StepType.ATOMIC,
                fn=s
            ))
        else:
            raise TypeError(
                f"Expected Step or callable, got {type(s)}"
            )

    # Nest as a sequence by default
    return Step(
        name=name,
        step_type=StepType.NESTED,
        steps=step_list
    )


class WorkflowBuilder:
    """
    Fluent API for building workflows.

    Provides a chainable interface for constructing
    complex workflows.

    Example:
        >>> builder = WorkflowBuilder("my_workflow")
        >>> builder.add_step("parse", parse_fn)
        >>> builder.add_step("validate", validate_fn)
        >>> workflow = builder.build()
    """

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self._steps: List[Step] = []

    def add_step(
        self,
        name: str,
        fn: Callable[[Any], Any],
        **metadata
    ) -> "WorkflowBuilder":
        """Add an atomic step to the workflow."""
        self._steps.append(Step(
            name=name,
            step_type=StepType.ATOMIC,
            fn=fn,
            metadata=metadata
        ))
        return self

    def add_sequence(
        self,
        *steps: Union[Step, Callable]
    ) -> "WorkflowBuilder":
        """Add a sequence of steps."""
        self._steps.append(sequence(*steps))
        return self

    def add_parallel(
        self,
        *steps: Union[Step, Callable]
    ) -> "WorkflowBuilder":
        """Add parallel steps."""
        self._steps.append(parallel(*steps))
        return self

    def add_nested(
        self,
        name: str,
        *steps: Union[Step, Callable]
    ) -> "WorkflowBuilder":
        """Add a nested sub-workflow."""
        self._steps.append(nest(name, *steps))
        return self

    def build(self) -> Workflow:
        """Build the final workflow."""
        if not self._steps:
            raise ValueError(
                "Cannot build workflow with no steps"
            )

        # Wrap all steps in a sequence if multiple
        if len(self._steps) == 1:
            root = self._steps[0]
        else:
            root = Step(
                name=f"{self.name}_root",
                step_type=StepType.SEQUENCE,
                steps=self._steps
            )

        return Workflow(
            name=self.name,
            root_step=root,
            description=self.description
        )
