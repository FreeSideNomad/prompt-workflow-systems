# Compositional Workflow Library

A minimal, educational framework for building composable AI
workflows using functional composition patterns.

## Overview

This library demonstrates how to build complex workflows by
composing simple, reusable components. It provides three core
operators:

- **`sequence()`**: Execute steps in order, threading output
  through each step
- **`parallel()`**: Execute steps concurrently, collecting
  results
- **`nest()`**: Create named sub-workflows for organization
  and reuse

## Installation

No installation required! This is a self-contained example
within the prompt-workflow-systems project.

```bash
cd /path/to/prompt-workflow-systems/code/examples/compositional-library
```

## Quick Start

### Basic Composition

```python
from framework import sequence, parallel, nest

# Sequential pipeline
pipeline = sequence(
    lambda x: x.strip(),
    lambda x: x.lower(),
    lambda x: x.split()
)

result = pipeline.execute("  HELLO WORLD  ")
# ['hello', 'world']
```

### Parallel Execution

```python
# Run multiple analyses concurrently
analyzers = parallel(
    lambda x: len(x),
    lambda x: x.upper(),
    lambda x: x.split()
)

results = analyzers.execute("hello world")
# [11, 'HELLO WORLD', ['hello', 'world']]
```

### Nested Workflows

```python
# Create reusable sub-workflows
preprocessing = nest(
    "clean_text",
    lambda x: x.strip(),
    lambda x: x.lower()
)

main_pipeline = sequence(
    preprocessing,
    lambda x: x.split(),
    lambda x: len(x)
)

result = main_pipeline.execute("  HELLO WORLD  ")
# 2
```

### WorkflowBuilder API

For more complex workflows, use the fluent builder:

```python
from framework import WorkflowBuilder

builder = WorkflowBuilder(
    name="text_analysis",
    description="Analyze text content"
)

builder.add_step("normalize", lambda x: x.lower())
builder.add_parallel(
    lambda x: len(x),
    lambda x: x.count(" ")
)
builder.add_step("format", lambda r: {
    "length": r[0],
    "spaces": r[1]
})

workflow = builder.build()
result = workflow.run("Hello World")
# {'length': 11, 'spaces': 1}
```

## Examples

### 1. Basic Composition

Demonstrates the three core operators with simple data
transformations:

```bash
python examples/basic_composition.py
```

**Output:**
- Sequential text processing
- Parallel data analysis
- Nested workflow organization
- Complex compositions

### 2. LLM Workflows

Real-world examples using the composition framework with LLMs:

```bash
# Set environment variables first
export PROMPT_API_KEY="your-anthropic-or-openai-key"
export PROMPT_API_MODEL="claude-sonnet-4-20250514"

python examples/llm_workflows.py
```

**Features demonstrated:**
- Parallel LLM analysis (summarization, sentiment, key
  extraction)
- Sequential refinement (draft → enhance → polish)
- WorkflowBuilder for complex LLM pipelines

## Running Tests

Comprehensive test suite validates all framework features:

```bash
python tests/test_composition.py
```

**Tests include:**
- Sequential composition (arithmetic, strings)
- Parallel execution (concurrent operations)
- Nested workflows (sub-workflow reuse)
- Complex compositions (multi-level nesting)
- WorkflowBuilder API (fluent interface)
- Error handling and metadata

## Architecture

### Core Components

**Step**: A single unit of work, either atomic (function) or
composite (sequence/parallel/nested).

**Workflow**: A named composition with a root step and
execution runtime.

**StepType**: Enum defining step types (ATOMIC, SEQUENCE,
PARALLEL, NESTED).

**WorkflowBuilder**: Fluent API for constructing workflows
programmatically.

### Composition Operators

**sequence(\*steps)**: Creates a pipeline where each step
receives the output of the previous step.

```python
# f(g(h(x)))
seq = sequence(h, g, f)
result = seq.execute(x)
```

**parallel(\*steps)**: Executes all steps concurrently with
the same input, returns list of results.

```python
# [f(x), g(x), h(x)]
par = parallel(f, g, h)
results = par.execute(x)
```

**nest(name, \*steps)**: Creates a named sub-workflow that
can be embedded in other workflows.

```python
# Named reusable component
preprocessing = nest("prep", f, g)
main = sequence(preprocessing, h)
```

### Design Philosophy

**Simplicity**: Minimal API surface, easy to learn and use.

**Composability**: All workflows are just Steps, enabling
infinite nesting.

**Type-safety**: Uses Python type hints for better IDE
support.

**Testability**: Pure functions make testing straightforward.

**Visualization**: Built-in workflow visualization for
debugging.

## Benefits

### 1. Code Reusability

Create sub-workflows once, reuse everywhere:

```python
text_cleaner = nest(
    "clean",
    lambda x: x.strip(),
    lambda x: x.lower()
)

# Reuse in multiple pipelines
pipeline1 = sequence(text_cleaner, tokenize)
pipeline2 = sequence(text_cleaner, analyze)
```

### 2. Clear Structure

Complex workflows become readable:

```python
content_pipeline = sequence(
    nest("extract", fetch_url, parse_html),
    nest("process", clean_text, tokenize),
    nest("analyze", sentiment, summarize)
)
```

### 3. Easy Testing

Test each component independently:

```python
def test_preprocessing():
    clean = nest("clean", strip, lower)
    assert clean.execute("  HELLO  ") == "hello"
```

### 4. Parallel Execution

Automatically run independent tasks concurrently:

```python
# All analyses run in parallel
analysis = parallel(
    summarize,
    extract_entities,
    classify_sentiment
)
```

## Limitations

### Current Scope

This is an **educational example**, not a production
framework. It demonstrates core concepts but lacks:

- Async/await support (uses ThreadPoolExecutor)
- Streaming capabilities
- Advanced error recovery
- State persistence
- Type validation at composition time
- Dependency injection
- Monitoring/observability hooks

### When to Use This

**Good for:**
- Learning compositional patterns
- Prototyping workflow structures
- Educational demonstrations
- Simple data pipelines

**Not ideal for:**
- Production systems requiring robustness
- Heavy async I/O workloads
- Complex error handling scenarios
- Systems requiring workflow versioning

## DIY vs Library Comparison

### This Minimal Framework

**Pros:**
- ~300 lines of code, fully understandable
- No external dependencies (beyond Python stdlib)
- Perfect for learning compositional concepts
- Easy to customize and extend

**Cons:**
- Limited features (no async, streaming, etc.)
- Manual error handling required
- No built-in monitoring or debugging tools

### LangChain LCEL

**Pros:**
- Production-ready with extensive features
- Streaming and async support built-in
- Rich ecosystem of integrations
- Battle-tested in real applications

**Cons:**
- Steep learning curve
- Heavy dependency footprint
- Opinionated abstractions
- Overkill for simple use cases

### LangGraph

**Pros:**
- Powerful state management
- Visual workflow representation
- Conditional branching and cycles
- Great for complex agentic systems

**Cons:**
- Even heavier than LCEL
- Requires understanding of graph concepts
- More complexity than needed for linear flows

### Recommendation

**Use this framework** for learning, prototyping, and simple
workflows where you want full control and understanding.

**Use LangChain/LangGraph** for production systems requiring
robustness, async/streaming, and extensive integrations.

**Build your own** if you need something in between - this
example provides a solid foundation to extend.

## Visualization

Workflows can visualize their structure:

```python
workflow = builder.build()
print(workflow.visualize())
```

**Output:**
```
Workflow: text_analysis
  Description: Analyze text content
  Sequence:
    [normalize]
    Parallel:
      [parallel_0]
      [parallel_1]
    [format]
```

## Advanced Patterns

### Conditional Execution

Add conditional logic using functions:

```python
def route_by_length(text):
    if len(text) > 100:
        return long_text_handler.execute(text)
    else:
        return short_text_handler.execute(text)

pipeline = sequence(preprocess, route_by_length)
```

### Error Handling

Wrap steps with error handlers:

```python
def safe_step(fn):
    def wrapper(input_data):
        try:
            return fn(input_data)
        except Exception as e:
            return {"error": str(e)}
    return wrapper

pipeline = sequence(
    safe_step(risky_operation),
    safe_step(another_risky_op)
)
```

### State Passing

Use dictionaries to pass complex state:

```python
pipeline = sequence(
    lambda x: {"text": x, "metadata": {}},
    lambda state: {
        **state,
        "tokens": state["text"].split()
    },
    lambda state: {
        **state,
        "count": len(state["tokens"])
    }
)
```

## Contributing

This is an educational example. Feel free to:

- Extend with new operators (map, filter, reduce)
- Add async support
- Implement streaming
- Create visualization tools
- Build domain-specific abstractions

See the main project README for contribution guidelines.

## Further Reading

- **COMPOSITION_GUIDE.md**: Comprehensive guide to
  compositional patterns (~1,000 words)
- **framework/core.py**: Full implementation with detailed
  comments
- **tests/test_composition.py**: Comprehensive test suite
  with examples

## License

Part of the "Prompt-Driven Agent Workflows" project.
See main project for license details.
