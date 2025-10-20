# Roles Examples

Specialized agent roles that define identity, capabilities,
and constraints.

## Available Examples

### Basic Roles

1. **planner.py** - Strategic planning agent
   - Breaks down complex goals into steps
   - Identifies dependencies
   - Sequences tasks logically

2. **executor.py** - Task execution agent
   - Follows plans precisely
   - Produces high-quality outputs
   - Reports blockers and issues

3. **critic.py** - Quality assurance agent
   - Evaluates outputs against criteria
   - Identifies specific weaknesses
   - Suggests concrete improvements

4. **coder.py** - Software engineering agent
   - Writes clean, documented code
   - Follows best practices
   - Handles edge cases

5. **summarizer.py** - Information synthesis agent
   - Distills complex information
   - Extracts key points
   - Maintains accuracy

6. **clarifier.py** - Ambiguity resolution agent
   - Identifies unclear requirements
   - Asks targeted questions
   - Validates understanding

### Composition

7. **multi_role_agent.py** - Role composition example
   - Single agent switching between roles
   - Demonstrates workflow integration
   - Shows role complementarity

## Usage Pattern

Each role follows this structure:

```python
from common import create_client

ROLE_PROMPT = """You are a [role description].

Your job is to:
- [Responsibility 1]
- [Responsibility 2]
- [Responsibility 3]

[Constraints and guidelines]"""

def perform_task(input: str) -> str:
    client = create_client()
    response = client.complete(
        prompt=input,
        system=ROLE_PROMPT,
        temperature=0.5
    )
    return response
```

## Key Concepts

### Identity
Who the agent is (e.g., "expert Python developer")

### Capabilities
What the agent can do (e.g., write code, review code)

### Responsibilities
What the agent should focus on

### Constraints
What the agent should avoid

## When to Use Roles

- **Specialization needed** - Each agent becomes expert
  in one domain
- **Complex workflows** - Different tasks require
  different expertise
- **Quality improvement** - Focused roles produce
  better results
- **Clarity** - Clear separation of concerns

## Running Examples

```bash
# Individual examples
python planner.py
python executor.py
python critic.py
python coder.py
python summarizer.py
python clarifier.py

# Composition example
python multi_role_agent.py
```

## Related Patterns

- Planner-Executor-Critic (PEC)
- Orchestrator-Worker
- Sequential Workflow

See: `research/03a-patterns-gof-formatted/`
