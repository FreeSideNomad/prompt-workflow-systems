# Prompt-Driven Workflow Examples

Working code examples for the "Prompt-Driven Agent Workflows"
guide.

## Quick Start

### 1. Install Dependencies

```bash
cd code
pip install -e ".[dev]"
```

### 2. Set Environment Variables

```bash
# For Anthropic Claude
export PROMPT_API_KEY="your-anthropic-key"
export PROMPT_API_MODEL="claude-sonnet-4-20250514"

# OR for OpenAI GPT
export PROMPT_API_KEY="your-openai-key"
export PROMPT_API_MODEL="gpt-4o"
```

### 3. Run an Example

```bash
cd examples/01-chain-of-thought
python basic_cot.py
```

## Project Structure

```
code/
├── common/           # Shared utilities
│   ├── prompt_client.py  # Unified LLM client
│   └── types.py          # Shared types
├── examples/         # Pattern implementations
│   ├── 01-chain-of-thought/
│   ├── 02-react/
│   └── ...
└── tests/            # Test suite
```

## Using the PromptClient

The `PromptClient` provides a unified interface for both
Anthropic and OpenAI:

```python
from common import create_client

# Automatically uses PROMPT_API_MODEL env var
client = create_client()

# Simple completion
response = client.complete("What is 2+2?")
print(response)

# With system prompt and parameters
response = client.complete(
    prompt="Explain quantum computing",
    system="You are a physics teacher",
    temperature=0.7,
    max_tokens=500
)
```

## Running Tests

```bash
pytest
```

## Examples by Pattern

- **01-chain-of-thought**: Step-by-step reasoning
- **02-react**: Reasoning + tool use
- **03-tree-of-thoughts**: Explore multiple paths
- **04-planner-executor-critic**: Multi-role workflow
- **05-self-consistency**: Multiple reasoning paths

(More patterns in examples/ directory)

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `PROMPT_API_KEY` | Yes | API key for LLM provider |
| `PROMPT_API_MODEL` | Yes | Model name (claude-* or gpt-*) |

## Troubleshooting

**Import errors:**
```bash
pip install -e ".[dev]"
```

**API authentication errors:**
```bash
# Check env vars are set
echo $PROMPT_API_KEY
echo $PROMPT_API_MODEL
```

**Rate limits:**
- Anthropic: Use lower tier model or add delays
- OpenAI: Check quota at platform.openai.com

## Contributing

See main project README for contribution guidelines.
