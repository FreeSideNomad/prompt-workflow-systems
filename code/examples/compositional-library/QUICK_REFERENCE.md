# Compositional Workflow Library - Quick Reference

## Installation & Setup

```bash
cd code/examples/compositional-library

# For LLM examples, set environment variables:
export PROMPT_API_KEY="your-key"
export PROMPT_API_MODEL="claude-sonnet-4-20250514"
```

## Core API

### Import

```python
from framework import sequence, parallel, nest, WorkflowBuilder
```

### sequence(*steps)

Execute steps in order, threading output through each.

```python
pipeline = sequence(
    lambda x: x.strip(),
    lambda x: x.lower(),
    lambda x: x.split()
)
result = pipeline.execute("  HELLO WORLD  ")
# ['hello', 'world']
```

### parallel(*steps)

Execute steps concurrently, return list of results.

```python
analyzers = parallel(
    lambda x: len(x),
    lambda x: x.upper(),
    lambda x: x.split()
)
results = analyzers.execute("hello world")
# [11, 'HELLO WORLD', ['hello', 'world']]
```

### nest(name, *steps)

Create named sub-workflow for organization and reuse.

```python
preprocess = nest(
    "preprocess",
    lambda x: x.strip(),
    lambda x: x.lower()
)

pipeline = sequence(
    preprocess,
    lambda x: x.split()
)
result = pipeline.execute("  HELLO  ")
# ['hello']
```

## WorkflowBuilder

Fluent API for building complex workflows.

```python
builder = WorkflowBuilder(
    name="analysis",
    description="Analyze text"
)

builder.add_step("clean", lambda x: x.lower())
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

## Common Patterns

### Pipeline (Sequential)

```python
# Data transformation pipeline
transform = sequence(
    validate,
    normalize,
    process,
    format_output
)
```

### Fan-out (Parallel)

```python
# Multiple analyses of same input
analyze_all = parallel(
    summarize,
    extract_entities,
    classify_sentiment
)
```

### Staged Processing

```python
# Stage 1, then parallel stage 2, then stage 3
workflow = sequence(
    stage1_preprocess,
    parallel(
        stage2_analyze_a,
        stage2_analyze_b,
        stage2_analyze_c
    ),
    stage3_aggregate
)
```

### Reusable Components

```python
# Define once, use many times
text_cleaner = nest(
    "clean",
    lambda x: x.strip(),
    lambda x: x.lower()
)

pipeline1 = sequence(text_cleaner, tokenize)
pipeline2 = sequence(text_cleaner, analyze)
pipeline3 = sequence(text_cleaner, summarize)
```

## Running Examples

### Basic Composition

```bash
python examples/basic_composition.py
```

Demonstrates:
- Sequential text processing
- Parallel data analysis
- Nested workflows
- Complex multi-level compositions

### LLM Workflows

```bash
python examples/llm_workflows.py
```

Demonstrates:
- Parallel LLM analysis
- Sequential refinement
- WorkflowBuilder with LLMs

## Running Tests

```bash
python tests/test_composition.py
```

14 tests covering all features.

## Visualization

```python
workflow = builder.build()
print(workflow.visualize())
```

Output:
```
Workflow: my_workflow
  Description: Process data
  Sequence:
    [step1]
    Parallel:
      [parallel_0]
      [parallel_1]
    [step2]
```

## Error Handling Pattern

```python
def safe_step(fn, default=None):
    def wrapper(input_data):
        try:
            return fn(input_data)
        except Exception as e:
            return default or {"error": str(e)}
    return wrapper

pipeline = sequence(
    safe_step(risky_operation),
    safe_step(another_risky_op)
)
```

## State Passing Pattern

```python
# Use dict to pass complex state
pipeline = sequence(
    lambda x: {"text": x, "meta": {}},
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

## Conditional Routing Pattern

```python
def route_by_length(text):
    if len(text) > 100:
        return long_handler.execute(text)
    else:
        return short_handler.execute(text)

pipeline = sequence(
    preprocess,
    route_by_length
)
```

## LLM Integration Pattern

```python
from common import create_client

client = create_client()

def make_analyzer(system_prompt):
    def analyze(text):
        return client.complete(
            prompt=text,
            system=system_prompt,
            temperature=0.3
        )
    return analyze

# Parallel LLM operations
multi_analysis = parallel(
    make_analyzer("Summarize this text"),
    make_analyzer("Extract key entities"),
    make_analyzer("Classify sentiment")
)
```

## Best Practices

1. **Keep steps pure**: Functions should not have side
   effects
2. **Name nested workflows**: Use descriptive names for
   reusability
3. **Test components**: Test each step independently
4. **Use parallel wisely**: Only for truly independent
   operations
5. **Handle errors**: Wrap risky operations in safe_step
   pattern
6. **Document workflows**: Use WorkflowBuilder with
   descriptions

## Limitations

- No async/await (uses ThreadPoolExecutor)
- No streaming support
- Basic error handling (manual wrapping needed)
- No built-in retry logic
- No state persistence
- No workflow versioning

For production systems, consider LangChain LCEL or LangGraph.

## Further Reading

- **README.md**: Full documentation and examples
- **COMPOSITION_GUIDE.md**: 1,625-word comprehensive guide
- **PROJECT_SUMMARY.md**: Project overview and assessment
- **framework/core.py**: Complete implementation
