# Contracts Examples

Structured input/output formats for reliable agent
communication.

## Overview

Contracts define:
- Expected data formats
- Type constraints
- Validation rules
- Interface specifications

## Examples

1. **structured_json.py** - Basic JSON contracts
   - TypedDict for type hints
   - JSON parsing and extraction
   - Fallback handling

2. **schema_validation.py** - Pydantic validation
   - Field constraints
   - Custom validators
   - Automatic type checking
   - Rich error messages

3. **multi_agent_contracts.py** - Multi-agent workflows
   - Input/output contracts per agent
   - Contract enforcement
   - Workflow orchestration
   - Error handling

## Why Contracts Matter

When agents collaborate, they need well-defined interfaces
that specify:
- What inputs an agent expects
- What outputs an agent produces
- Data formats and types
- Validation rules

## Contract Levels

### Level 1: TypedDict (Basic)

```python
from typing import TypedDict, List

class ReviewOutput(TypedDict):
    summary: str
    bugs: List[str]
    score: int
```

Benefits:
- Type hints for IDE support
- Documentation
- No runtime validation

### Level 2: Pydantic (Validated)

```python
from pydantic import BaseModel, Field

class ReviewOutput(BaseModel):
    summary: str = Field(..., min_length=10)
    bugs: List[str] = Field(default_factory=list)
    score: int = Field(..., ge=1, le=10)

    def has_critical_issues(self) -> bool:
        return len(self.bugs) > 0
```

Benefits:
- Runtime validation
- Custom validators
- Rich error messages
- Methods on models

### Level 3: Multi-Agent Contracts

```python
class PlannerOutput(BaseModel):
    steps: List[str] = Field(..., min_length=1)
    complexity: str

class ExecutorInput(BaseModel):
    plan: PlannerOutput
    context: str = ""
```

Benefits:
- Agent interface contracts
- Type-safe workflows
- Contract violations detected early

## JSON Output Pattern

To get structured JSON from LLMs:

1. **Specify in system prompt**
```python
system = """Respond ONLY with valid JSON:
{
  "field1": "value",
  "field2": ["list", "of", "items"]
}"""
```

2. **Extract JSON from response**
```python
text = response
start = text.find("{")
end = text.rfind("}") + 1
data = json.loads(text[start:end])
```

3. **Validate with contract**
```python
validated = MyContract(**data)
```

## Best Practices

1. **Use Pydantic for production** - Validation catches
   errors early
2. **Keep contracts simple** - Complex schemas are harder
   to generate
3. **Provide examples** - Show LLM expected format
4. **Handle failures gracefully** - LLMs don't always
   return perfect JSON
5. **Use temperature=0.0** - More deterministic for
   structured output

## Running Examples

```bash
# Basic JSON contracts
python structured_json.py

# Pydantic validation
python schema_validation.py

# Multi-agent workflows
python multi_agent_contracts.py
```

## Common Issues

### Issue: JSON not valid
**Solution:** Use lower temperature, be more explicit in
prompt

### Issue: Missing required fields
**Solution:** Use Field(...) with Pydantic, provide
defaults

### Issue: Wrong types
**Solution:** Pydantic validates automatically, use
validators

## Related Patterns

- Planner-Executor-Critic
- Sequential Workflow
- Orchestrator-Worker

See: `research/03a-patterns-gof-formatted/`
