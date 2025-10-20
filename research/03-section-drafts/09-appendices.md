# Section 9: Appendices

## Appendix A: Code Repository Structure

### Overview

This guide includes a companion code repository with working implementations of all 15 patterns. Code examples in the main text are simplified for readability and print-friendliness. Full implementations with complete error handling, logging, and documentation are available in the `code/` directory.

### Repository Structure

```
code/
├── common.py              # Shared utilities (client creation, helpers)
├── examples/
│   ├── 01-chain-of-thought/
│   │   ├── README.md
│   │   ├── basic_cot.py
│   │   └── advanced_cot.py
│   ├── 02-react/
│   │   ├── README.md
│   │   ├── basic_react.py
│   │   └── advanced_react.py
│   ├── 03-tree-of-thoughts/
│   │   ├── README.md
│   │   └── basic_tot.py
│   ├── 04-planner-executor-critic/
│   │   ├── README.md
│   │   └── basic_pec.py
│   ├── 05-self-consistency/
│   │   ├── README.md
│   │   └── basic_self_consistency.py
│   ├── 06-reflexion/
│   │   ├── README.md
│   │   └── basic_reflexion.py
│   ├── 07-clarifier-loop/
│   │   ├── README.md
│   │   └── basic_clarifier_loop.py
│   ├── 08-modular-prompt-packs-skills/
│   │   ├── README.md
│   │   ├── basic_skills.py
│   │   └── sample-skills/
│   │       ├── math-helper/
│   │       └── writing-assistant/
│   ├── 09-orchestrator-worker/
│   │   ├── README.md
│   │   └── basic_orchestrator_worker.py
│   ├── 10-sequential-workflow/
│   │   ├── README.md
│   │   └── basic_sequential_workflow.py
│   ├── 11-prompt-chaining/
│   │   ├── README.md
│   │   └── basic_prompt_chaining.py
│   ├── 12-routing/
│   │   ├── README.md
│   │   └── basic_routing.py
│   ├── 13-memory-patterns/
│   │   ├── README.md
│   │   └── basic_memory_patterns.py
│   ├── 14-vector-store-rag/
│   │   ├── README.md
│   │   └── basic_vector_store_rag.py
│   └── 15-hierarchical-workflow/
│       ├── README.md
│       └── basic_hierarchical_workflow.py
└── requirements.txt       # Python dependencies
```

### Code in This Guide

Throughout this guide, code examples include a header indicating where to find the full implementation:

```python
# Simplified for illustration
# Full implementation: code/examples/01-chain-of-thought/basic_cot.py

def example_function():
    # Only core logic shown here
    pass
```

This approach keeps the guide readable in print and PDF formats while providing access to complete, runnable code.

---

## Appendix B: Running the Examples

### Prerequisites

1. **Python 3.9+** installed on your system
2. **Anthropic API key** (get one at https://console.anthropic.com/)

### Setup Instructions

```bash
# 1. Clone or download the repository
cd code/

# 2. Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
# Create a .env file in the code/ directory:
echo "ANTHROPIC_API_KEY=your_key_here" > .env
```

### Running Examples

Each pattern directory contains a `basic_*.py` file that demonstrates the pattern:

```bash
# Run a specific example
python examples/01-chain-of-thought/basic_cot.py

# Run another example
python examples/02-react/basic_react.py
```

Each example includes:
- Clear console output showing the pattern in action
- Commented code explaining key concepts
- Multiple test cases demonstrating different scenarios

### Understanding the Output

Examples are designed to be educational, showing:
1. **Input:** What task or problem is being solved
2. **Process:** Step-by-step execution (thoughts, actions, iterations)
3. **Output:** Final result
4. **Metrics:** Token usage, latency, iteration counts (where applicable)

### Common Utilities (`common.py`)

All examples use shared utilities for consistency:

```python
from common import create_client

client = create_client()  # Automatically loads API key from .env
```

The common module provides:
- API client creation
- Error handling helpers
- Logging utilities
- Token counting functions

### Troubleshooting

**Issue:** `ModuleNotFoundError: No module named 'anthropic'`
- **Solution:** Make sure you've activated the virtual environment and run `pip install -r requirements.txt`

**Issue:** API key errors
- **Solution:** Verify your `.env` file exists in the `code/` directory and contains a valid API key

**Issue:** Rate limit errors
- **Solution:** Examples include retry logic, but you may need to add delays between runs

---

## Appendix C: Pattern Quick Reference

### Pattern Index

| Pattern | Category | Best For | Complexity | Code |
|---------|----------|----------|------------|------|
| Chain-of-Thought | Reasoning | Math/logic problems | Low | `code/examples/01-chain-of-thought/` |
| ReAct | Reasoning | Tool use, multi-step tasks | Medium | `code/examples/02-react/` |
| Tree-of-Thoughts | Reasoning | Exploration, search | High | `code/examples/03-tree-of-thoughts/` |
| Planner-Executor-Critic | Orchestration | Complex planning tasks | Medium | `code/examples/04-planner-executor-critic/` |
| Self-Consistency | Reasoning | Reliability through voting | Medium | `code/examples/05-self-consistency/` |
| Reflexion | Reasoning | Learning from failures | Medium | `code/examples/06-reflexion/` |
| Clarifier-Loop | Capability | Quality refinement | Medium | `code/examples/07-clarifier-loop/` |
| Skills | Capability | Reusable prompts | Low | `code/examples/08-modular-prompt-packs-skills/` |
| Orchestrator-Worker | Orchestration | Parallel delegation | Medium | `code/examples/09-orchestrator-worker/` |
| Sequential Workflow | Orchestration | Linear pipelines | Low | `code/examples/10-sequential-workflow/` |
| Prompt Chaining | Orchestration | Modular steps | Low | `code/examples/11-prompt-chaining/` |
| Routing | Orchestration | Multi-domain systems | Medium | `code/examples/12-routing/` |
| Memory Patterns | Capability | Conversation context | Medium | `code/examples/13-memory-patterns/` |
| Vector Store RAG | Capability | Knowledge retrieval | Medium | `code/examples/14-vector-store-rag/` |
| Hierarchical Workflow | Orchestration | Multi-level org | High | `code/examples/15-hierarchical-workflow/` |

---

## Appendix D: Glossary

**Agent:** System combining LLM with reasoning loop, tools, and optional memory to accomplish goals autonomously.

**Chain-of-Thought (CoT):** Prompting technique that elicits step-by-step reasoning before final answer.

**Clarifier-Loop:** Pattern using generator-evaluator feedback to iteratively improve outputs.

**Circuit Breaker:** Error-handling pattern that stops execution after threshold failures to prevent cascading errors.

**Embedding:** Vector representation of text enabling semantic similarity search.

**Few-Shot Prompting:** Providing examples in prompt to guide model behavior.

**Hallucination:** LLM generating plausible but incorrect or ungrounded information.

**Human-in-the-Loop (HITL):** Integrating human judgment or approval into agent workflows.

**LangChain:** Framework for building LLM applications with composable components (chains, agents, tools).

**LangGraph:** Extension of LangChain for stateful, graph-based workflows with cycles and persistence.

**Memory (Agent):** Capability to maintain context across interactions (short-term, long-term, entity memory).

**Orchestrator:** Component coordinating multiple agents or workflow steps.

**Pattern:** Reusable solution to recurring design problem in agent workflows.

**Planner-Executor-Critic (PEC):** Pattern separating planning, execution, and evaluation into specialized roles.

**Prompt:** Natural language instruction provided to LLM.

**Prompt Chaining:** Breaking complex task into sequence of simpler prompts.

**RAG (Retrieval-Augmented Generation):** Augmenting LLM responses with relevant documents retrieved from knowledge base.

**ReAct:** Pattern interleaving reasoning (thought) and acting (tool use).

**Reflexion:** Learning from failures through reflection and retry.

**Routing:** Classifying requests by intent and dispatching to appropriate handlers.

**Self-Consistency:** Generating multiple solutions independently and selecting via majority vote.

**Sequential Workflow:** Linear pipeline where each step transforms previous step's output.

**Skill:** Packaged prompt template with metadata (Anthropic Skills format).

**Tool:** External capability agent can invoke (search, calculator, API, database).

**Tree-of-Thoughts (ToT):** Exploring multiple reasoning paths using search algorithms.

**Vector Store:** Database storing embeddings for semantic similarity search.

**Workflow:** Structured sequence or graph of steps to accomplish goal.

---

## Appendix E: Framework Comparison

### LangChain vs. LangGraph vs. AutoGen vs. CrewAI

| Feature | LangChain | LangGraph | AutoGen | CrewAI |
|---------|-----------|-----------|---------|---------|
| **Focus** | Composable chains | Stateful graphs | Multi-agent conversation | Role-based teams |
| **State Management** | Limited (memory) | Built-in (checkpointing) | Message-based | Task-based |
| **Control Flow** | Linear chains | Cyclic graphs | Conversational | Sequential/Hierarchical |
| **Human-in-Loop** | Manual | Native support | Limited | Limited |
| **Complexity** | Medium | High | Medium | Low |
| **Best For** | Simple pipelines | Complex workflows | Agent collaboration | Team simulations |
| **Learning Curve** | Moderate | Steep | Moderate | Gentle |

### When to Use Each

**LangChain:**
- Building simple prompt chains
- Quick prototyping
- Mature ecosystem of integrations

**LangGraph:**
- Complex workflows with cycles
- Need state persistence
- Human-in-the-loop workflows
- Production-grade applications

**AutoGen:**
- Multi-agent conversations
- Emergent agent behaviors
- Research/experimentation

**CrewAI:**
- Role-based team simulations
- Hierarchical task delegation
- Business process automation

---

## Appendix F: Common Pitfalls and Solutions

### Pitfall 1: Over-Engineering

**Problem:** Using complex patterns for simple tasks.

**Example:**
```python
# Overkill for "translate English to French"
hierarchical_workflow_with_pec_and_reflexion(translation_task)
```

**Solution:** Start simple, add complexity only when needed.

```python
# Sufficient for translation
simple_prompt(translation_task)
```

---

### Pitfall 2: Infinite Loops

**Problem:** Reflexion/clarifier loops without termination conditions.

**Bad:**
```python
while not perfect(output):
    output = refine(output)  # May never terminate!
```

**Good:**
```python
for i in range(max_iterations):
    if quality(output) >= threshold:
        break
    output = refine(output)
```

---

### Pitfall 3: Ignoring Errors

**Problem:** Not handling LLM failures gracefully.

**Bad:**
```python
result = llm(prompt)  # Crashes on rate limit!
```

**Good:**
```python
try:
    result = llm_with_retry(prompt, max_retries=3)
except APIError as e:
    result = fallback_response(e)
```

---

### Pitfall 4: Poor Observability

**Problem:** Can't debug workflow failures.

**Bad:**
```python
return final_result  # No trace of intermediate steps
```

**Good:**
```python
logger.info(f"Step 1: {step1_result}")
logger.info(f"Step 2: {step2_result}")
return final_result
```

---

### Pitfall 5: Unvalidated Outputs

**Problem:** Assuming LLM always returns expected format.

**Bad:**
```python
data = json.loads(llm_output)  # May fail if invalid JSON!
```

**Good:**
```python
try:
    data = json.loads(llm_output)
    validate_schema(data)
except (JSONDecodeError, ValidationError):
    data = repair_or_regenerate(llm_output)
```

---

## Appendix G: Setup and Installation

### Basic Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install core dependencies
pip install anthropic langchain langchain-anthropic langgraph

# Optional: Install additional tools
pip install chromadb  # Vector store
pip install pandas numpy  # Data processing
```

### Environment Variables

```bash
# .env file
ANTHROPIC_API_KEY=your_key_here
LANGCHAIN_API_KEY=your_langsmith_key  # Optional, for tracing
LANGCHAIN_TRACING_V2=true  # Enable LangSmith tracing
```

### Project Structure

```
my-agent-project/
├── .env
├── requirements.txt
├── agents/
│   ├── __init__.py
│   ├── planner.py
│   ├── executor.py
│   └── critic.py
├── workflows/
│   ├── __init__.py
│   ├── pec_workflow.py
│   └── research_workflow.py
├── skills/
│   ├── coder.md
│   ├── reviewer.md
│   └── summarizer.md
├── tests/
│   ├── test_agents.py
│   └── test_workflows.py
└── main.py
```

---

## Appendix H: Additional Resources

### Academic Papers

**Foundational:**
1. Wei et al. (2022). *Chain-of-Thought Prompting*
2. Yao et al. (2022). *ReAct: Synergizing Reasoning and Acting*
3. Yao et al. (2023). *Tree of Thoughts*
4. Lewis et al. (2020). *Retrieval-Augmented Generation*

**Advanced:**
5. Shinn et al. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning*
6. Zhou et al. (2023). *Language Agent Tree Search*
7. Yu et al. (2025). *Agent Workflow Memory*

### Documentation

- **Anthropic:** https://docs.anthropic.com/
- **LangChain:** https://python.langchain.com/docs/
- **LangGraph:** https://langchain-ai.github.io/langgraph/
- **AutoGen:** https://microsoft.github.io/autogen/
- **CrewAI:** https://docs.crewai.com/

### Tools and Libraries

- **Prompt Engineering:** Anthropic Workbench, OpenAI Playground
- **Vector Stores:** Chroma, Pinecone, Weaviate, Qdrant
- **Evaluation:** LangSmith, OpenAI Evals, HuggingFace Evaluate
- **Monitoring:** LangSmith, Weights & Biases, Datadog

### Communities

- **Discord:** LangChain, AutoGen, CrewAI servers
- **GitHub:** Explore repos with "llm-agents", "prompt-engineering" topics
- **Twitter/X:** Follow @AnthropicAI, @LangChainAI, researchers in space

### Courses and Tutorials

- **DeepLearning.AI:** LangChain courses, prompt engineering
- **Anthropic:** Prompt engineering guide
- **YouTube:** Many channels cover agent frameworks and patterns

---

## Appendix I: Contributing to This Guide

This guide is open for community contributions:

**How to contribute:**
1. Report errors or unclear sections
2. Suggest new patterns or examples
3. Share case studies from your experience
4. Improve code examples
5. Translate to other languages

**Future editions may include:**
- More case studies
- Additional patterns as they emerge
- Framework-specific implementations
- Video tutorials
- Interactive notebooks

---

## Appendix J: Pattern Composition Cheat Sheet

### Common Compositions

**RAG + ReAct:**
```
ReAct agent uses RAG as a tool for knowledge retrieval
```

**PEC + Reflexion:**
```
PEC workflow with Reflexion loop for quality improvement
```

**Hierarchical + Skills:**
```
Each level of hierarchy uses Skills for specialized prompts
```

**Routing + Memory:**
```
Router with conversational memory for context-aware routing
```

**Sequential + CoT:**
```
Each step in sequence uses Chain-of-Thought reasoning
```

---

## Appendix K: Version History

**Version 1.0 (2025-10-19):**
- Initial release
- 15 GoF-formatted patterns
- 8 main sections + appendices
- ~65,000 words total
- Focus on Anthropic Claude, LangChain, LangGraph

**Future versions:**
- Planned updates as field evolves
- Community contributions
- Additional frameworks and examples

---

*Appendices compiled: 2025-10-19*
*Word count: ~1,400 words*
*Status: Ready for integration*
