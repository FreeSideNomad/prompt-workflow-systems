#!/usr/bin/env python3
"""
Tests for compositional workflow framework.

Validates core operators and workflow execution.
"""

import sys
import os

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..")
)

from framework import (
    sequence,
    parallel,
    nest,
    WorkflowBuilder,
    Step,
    StepType
)


def test_sequence_basic():
    """Test basic sequential composition."""
    # Create simple arithmetic sequence
    seq = sequence(
        lambda x: x + 1,
        lambda x: x * 2,
        lambda x: x - 3
    )

    result = seq.execute(5)
    # (5 + 1) * 2 - 3 = 9
    assert result == 9, f"Expected 9, got {result}"
    print("✓ test_sequence_basic passed")


def test_sequence_string_processing():
    """Test sequence with string operations."""
    seq = sequence(
        lambda x: x.strip(),
        lambda x: x.lower(),
        lambda x: x.replace(" ", "_")
    )

    result = seq.execute("  Hello World  ")
    assert result == "hello_world"
    print("✓ test_sequence_string_processing passed")


def test_parallel_basic():
    """Test basic parallel composition."""
    par = parallel(
        lambda x: x + 1,
        lambda x: x * 2,
        lambda x: x ** 2
    )

    results = par.execute(5)

    assert len(results) == 3
    assert results[0] == 6   # 5 + 1
    assert results[1] == 10  # 5 * 2
    assert results[2] == 25  # 5 ** 2
    print("✓ test_parallel_basic passed")


def test_parallel_string_operations():
    """Test parallel with string operations."""
    par = parallel(
        lambda x: x.upper(),
        lambda x: x.lower(),
        lambda x: len(x),
        lambda x: x.split()
    )

    results = par.execute("Hello World")

    assert results[0] == "HELLO WORLD"
    assert results[1] == "hello world"
    assert results[2] == 11
    assert results[3] == ["Hello", "World"]
    print("✓ test_parallel_string_operations passed")


def test_nest_basic():
    """Test nested workflow composition."""
    preprocessing = nest(
        "preprocessing",
        lambda x: x.strip(),
        lambda x: x.lower()
    )

    result = preprocessing.execute("  HELLO  ")
    assert result == "hello"
    print("✓ test_nest_basic passed")


def test_nest_in_sequence():
    """Test nested workflows within sequences."""
    preprocessing = nest(
        "preprocessing",
        lambda x: x.strip(),
        lambda x: x.lower()
    )

    pipeline = sequence(
        preprocessing,
        lambda x: x.split(),
        lambda x: len(x)
    )

    result = pipeline.execute("  Hello World  ")
    assert result == 2
    print("✓ test_nest_in_sequence passed")


def test_complex_composition():
    """Test complex nested composition."""
    # Build a complex workflow
    stage1 = nest(
        "normalization",
        lambda x: x.strip(),
        lambda x: x.lower()
    )

    stage2 = parallel(
        lambda x: len(x),
        lambda x: x.count(" "),
        lambda x: x.split()
    )

    stage3 = sequence(
        lambda results: {
            "length": results[0],
            "spaces": results[1],
            "words": results[2]
        }
    )

    pipeline = sequence(stage1, stage2, stage3)

    result = pipeline.execute("  Hello World Test  ")

    assert result["length"] == 16
    assert result["spaces"] == 2
    assert result["words"] == ["hello", "world", "test"]
    print("✓ test_complex_composition passed")


def test_workflow_builder_basic():
    """Test WorkflowBuilder API."""
    builder = WorkflowBuilder("test_workflow")

    builder.add_step("add", lambda x: x + 1)
    builder.add_step("multiply", lambda x: x * 2)
    builder.add_step("subtract", lambda x: x - 3)

    workflow = builder.build()

    result = workflow.run(5)
    # (5 + 1) * 2 - 3 = 9
    assert result == 9
    print("✓ test_workflow_builder_basic passed")


def test_workflow_builder_parallel():
    """Test WorkflowBuilder with parallel steps."""
    builder = WorkflowBuilder("parallel_test")

    builder.add_parallel(
        lambda x: x + 1,
        lambda x: x * 2,
        lambda x: x ** 2
    )

    workflow = builder.build()
    results = workflow.run(5)

    assert len(results) == 3
    assert results[0] == 6
    assert results[1] == 10
    assert results[2] == 25
    print("✓ test_workflow_builder_parallel passed")


def test_workflow_builder_nested():
    """Test WorkflowBuilder with nested workflows."""
    builder = WorkflowBuilder("nested_test")

    builder.add_nested(
        "preprocessing",
        lambda x: x.strip(),
        lambda x: x.lower()
    )

    builder.add_step("split", lambda x: x.split())

    workflow = builder.build()
    result = workflow.run("  HELLO WORLD  ")

    assert result == ["hello", "world"]
    print("✓ test_workflow_builder_nested passed")


def test_workflow_visualization():
    """Test workflow visualization."""
    builder = WorkflowBuilder(
        "viz_test",
        "Test visualization"
    )

    builder.add_step("step1", lambda x: x)
    builder.add_parallel(
        lambda x: x + 1,
        lambda x: x * 2
    )

    workflow = builder.build()
    viz = workflow.visualize()

    assert "Workflow: viz_test" in viz
    assert "Description: Test visualization" in viz
    print("✓ test_workflow_visualization passed")


def test_step_types():
    """Test Step type creation."""
    atomic = Step(
        name="atomic",
        step_type=StepType.ATOMIC,
        fn=lambda x: x + 1
    )

    result = atomic.execute(5)
    assert result == 6
    print("✓ test_step_types passed")


def test_error_handling():
    """Test error handling in workflows."""
    # Test atomic step without function
    try:
        step = Step(
            name="bad",
            step_type=StepType.ATOMIC
        )
        step.execute(5)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "missing fn" in str(e)
        print("✓ test_error_handling passed")


def test_metadata():
    """Test metadata storage in steps."""
    builder = WorkflowBuilder("metadata_test")

    builder.add_step(
        "tagged",
        lambda x: x,
        version="1.0",
        author="test"
    )

    workflow = builder.build()

    # Access metadata from root step
    if workflow.root_step.step_type == StepType.SEQUENCE:
        first_step = workflow.root_step.steps[0]
        assert first_step.metadata["version"] == "1.0"
        assert first_step.metadata["author"] == "test"
    else:
        assert workflow.root_step.metadata["version"] == "1.0"
        assert workflow.root_step.metadata["author"] == "test"

    print("✓ test_metadata passed")


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("Running Compositional Framework Tests")
    print("=" * 60)
    print()

    tests = [
        test_sequence_basic,
        test_sequence_string_processing,
        test_parallel_basic,
        test_parallel_string_operations,
        test_nest_basic,
        test_nest_in_sequence,
        test_complex_composition,
        test_workflow_builder_basic,
        test_workflow_builder_parallel,
        test_workflow_builder_nested,
        test_workflow_visualization,
        test_step_types,
        test_error_handling,
        test_metadata,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} error: {e}")
            failed += 1

    print()
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
