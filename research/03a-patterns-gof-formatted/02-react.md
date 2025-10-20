# ReAct Pattern (Reasoning + Acting)

## Pattern Name and Classification

**Name:** ReAct (Reasoning + Acting)
**Classification:** Agent Action Pattern
**Category:** Behavioral Pattern

---

## Intent

Enable language model agents to solve complex tasks by interleaving reasoning (thought generation) with action execution (tool use) in an iterative loop, combining the LLM's internal knowledge with external information retrieval and task execution capabilities.

---

## Also Known As

- Reason-Act Cycle
- Thought-Action-Observation Loop
- Interactive Reasoning Pattern
- Tool-Using Agent Pattern

---

## Motivation

### Problem Scenario

You're building an agent to answer questions like:

> "What is the capital of the country where the 2024 Summer Olympics were held?"

A pure reasoning approach (like Chain-of-Thought) cannot answer this without current knowledge:
- LLMs have knowledge cutoffs
- Real-time information is unavailable
- External verification is impossible

A pure acting approach (just calling tools) lacks reasoning:
- Doesn't know which tools to use
- Cannot decompose complex queries
- Fails to synthesize information

### Solution

ReAct combines reasoning and acting in an iterative loop:

```
Thought: I need to find where the 2024 Summer Olympics were held.
Action: search("2024 Summer Olympics location")
Observation: The 2024 Summer Olympics were held in Paris, France.

Thought: Now I know the Olympics were in France. I need France's capital.
Action: search("capital of France")
Observation: The capital of France is Paris.

Thought: I have all the information needed to answer.
Answer: Paris
```

By interleaving reasoning with action, the agent can:
- Break down complex queries
- Retrieve external information
- Verify and update its understanding
- Execute multi-step tasks

---

## Applicability

Use ReAct when:

- **External information required:** Current events, databases, APIs
- **Tool execution needed:** Calculations, file operations, system commands
- **Multi-step tasks:** Requires planning and intermediate results
- **Verification important:** Need to check facts or validate assumptions
- **Interactive environments:** Agent must respond to environmental feedback
- **Dynamic problem-solving:** Query decomposition not known in advance

Do NOT use when:
- **Pure reasoning sufficient:** Problem solvable with LLM knowledge alone
- **Single-step queries:** No benefit from iterative loop
- **No tools available:** ReAct requires executable actions
- **Extremely low latency:** Loop iterations increase response time

---

## Structure

### Conceptual Architecture

```
┌─────────────────────────────────────┐
│         ReAct Agent                 │
├─────────────────────────────────────┤
│  State:                             │
│  - Query                            │
│  - Thought history                  │
│  - Action history                   │
│  - Observation history              │
│  - Max iterations                   │
└─────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────┐
│  Loop (until answer or max):        │
│  1. Thought → 2. Action → 3. Obs    │
└─────────────────────────────────────┘
         │
         ↓
    ┌────────┐      ┌─────────┐
    │  LLM   │←────→│  Tools  │
    └────────┘      └─────────┘
```

### Execution Flow

```
User Query
    ↓
╔═══════════════════════════════╗
║  ReAct Loop                   ║
║  ┌─────────────────────────┐  ║
║  │ Thought (LLM reasoning) │  ║
║  └─────────────────────────┘  ║
║           ↓                   ║
║  ┌─────────────────────────┐  ║
║  │ Action (tool selection) │  ║
║  └─────────────────────────┘  ║
║           ↓                   ║
║  ┌─────────────────────────┐  ║
║  │ Observation (result)    │  ║
║  └─────────────────────────┘  ║
║           ↓                   ║
║     [Continue or Answer?]     ║
╚═══════════════════════════════╝
    ↓
Final Answer
```

---

## Participants

### 1. ReActAgent
**Responsibilities:**
- Orchestrates the Thought-Action-Observation loop
- Maintains conversation state and history
- Decides when to terminate (answer reached or max iterations)
- Formats prompts for the LLM with trajectory history

### 2. Language Model (LLM)
**Responsibilities:**
- Generates thoughts (reasoning about current state)
- Selects actions (which tool to call with what parameters)
- Produces final answer when sufficient information gathered

### 3. Tool Provider / Tool Registry
**Responsibilities:**
- Provides available tools/actions
- Executes selected actions
- Returns observations (action results)

### 4. ReActState
**Responsibilities:**
- Tracks query, thoughts, actions, observations
- Maintains iteration count
- Stores tool execution results

---

## Collaborations

### Interaction Sequence

1. **User** submits query to **ReActAgent**
2. **ReActAgent** initializes **ReActState** with query
3. **Loop begins:**
   - **ReActAgent** prompts **LLM** with current state
   - **LLM** generates **Thought** (reasoning)
   - **LLM** generates **Action** (tool call)
   - **ReActAgent** submits action to **Tool Provider**
   - **Tool Provider** executes and returns **Observation**
   - **ReActAgent** updates **ReActState**
4. **Loop continues** until:
   - **LLM** produces final answer, OR
   - Max iterations reached
5. **ReActAgent** returns result to **User**

### Sequence Diagram

```
User    ReActAgent    LLM    ToolProvider
 |          |          |          |
 |--query-->|          |          |
 |          |--prompt->|          |
 |          |          |          |
 |          |<-thought-|          |
 |          |<-action--|          |
 |          |                     |
 |          |-------execute------>|
 |          |<----observation-----|
 |          |                     |
 |          |--prompt->|          |
 |          |<-thought-|          |
 |          |<-action--|          |
 |          |-------execute------>|
 |          |<----observation-----|
 |          |                     |
 |          |--prompt->|          |
 |          |<--answer-|          |
 |<--result-|          |          |
```

---

## Consequences

### Benefits

1. **Combines Internal & External Knowledge:**
   - LLM reasoning + real-world information retrieval
   - Overcomes knowledge cutoff limitations

2. **Handles Complex, Multi-Step Tasks:**
   - Decomposes queries dynamically
   - Adapts based on intermediate results

3. **Transparency:**
   - Explicit thought process visible
   - Tool calls are traceable
   - Easier to debug than opaque actions

4. **Flexible & Extensible:**
   - Add new tools without retraining
   - Generalizes across task domains

5. **Grounded in Reality:**
   - Uses real data sources
   - Can execute actual operations (file I/O, API calls, etc.)

### Drawbacks

1. **Increased Latency:**
   - Multiple LLM calls per query
   - Tool execution time
   - Iterative nature adds delay

2. **Higher Cost:**
   - More LLM invocations than single-shot prompting
   - Token usage grows with trajectory length

3. **Potential for Infinite Loops:**
   - Agent may repeat unsuccessful actions
   - Requires max iteration safeguards

4. **Hallucinated Actions:**
   - LLM may propose non-existent tools
   - May generate malformed tool parameters

5. **Complexity:**
   - More components than simple prompting
   - Requires tool infrastructure

---

## Implementation

### Basic Python Implementation

```python
from typing import List, Dict, Callable, Optional
import anthropic

class ReActAgent:
    """
    Implements the ReAct (Reasoning + Acting) pattern.
    """

    def __init__(
        self,
        llm_client: anthropic.Anthropic,
        tools: Dict[str, Callable],
        max_iterations: int = 10,
        model: str = "claude-sonnet-4-5"
    ):
        """
        Args:
            llm_client: Anthropic client
            tools: Dict mapping tool names to callable functions
            max_iterations: Maximum thought-action-observation cycles
            model: Model name
        """
        self.client = llm_client
        self.tools = tools
        self.max_iterations = max_iterations
        self.model = model

    def run(self, query: str) -> Dict:
        """
        Execute ReAct loop for the given query.

        Returns:
            dict with 'answer', 'trajectory', 'iterations'
        """
        trajectory = []
        state = {
            "query": query,
            "thoughts": [],
            "actions": [],
            "observations": []
        }

        for iteration in range(self.max_iterations):
            # Generate thought and action
            prompt = self._build_prompt(state)
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )

            output = response.content[0].text
            thought, action, answer = self._parse_output(output)

            # Check if final answer reached
            if answer:
                return {
                    "answer": answer,
                    "trajectory": trajectory,
                    "iterations": iteration + 1
                }

            # Execute action
            observation = self._execute_action(action)

            # Update state
            state["thoughts"].append(thought)
            state["actions"].append(action)
            state["observations"].append(observation)

            trajectory.append({
                "thought": thought,
                "action": action,
                "observation": observation
            })

        # Max iterations reached
        return {
            "answer": "Max iterations reached without finding answer.",
            "trajectory": trajectory,
            "iterations": self.max_iterations
        }

    def _build_prompt(self, state: Dict) -> str:
        """Build ReAct prompt with trajectory history."""
        parts = [
            "You are a helpful assistant that can use tools to answer questions.",
            f"\nAvailable tools: {', '.join(self.tools.keys())}",
            "\nRespond in this format:",
            "Thought: [your reasoning about what to do next]",
            "Action: [tool_name(arguments)]",
            "OR",
            "Answer: [final answer]\n",
            f"Question: {state['query']}\n"
        ]

        # Add trajectory history
        for thought, action, obs in zip(
            state["thoughts"],
            state["actions"],
            state["observations"]
        ):
            parts.append(f"Thought: {thought}")
            parts.append(f"Action: {action}")
            parts.append(f"Observation: {obs}\n")

        return "\n".join(parts)

    def _parse_output(self, output: str) -> tuple:
        """Parse LLM output into thought, action, and answer."""
        thought = ""
        action = ""
        answer = ""

        for line in output.strip().split('\n'):
            if line.startswith("Thought:"):
                thought = line.replace("Thought:", "").strip()
            elif line.startswith("Action:"):
                action = line.replace("Action:", "").strip()
            elif line.startswith("Answer:"):
                answer = line.replace("Answer:", "").strip()

        return thought, action, answer

    def _execute_action(self, action_str: str) -> str:
        """Execute the selected action."""
        try:
            # Parse action: tool_name(args)
            if '(' not in action_str:
                return "Error: Invalid action format"

            tool_name = action_str.split('(')[0].strip()
            args_str = action_str.split('(', 1)[1].rsplit(')', 1)[0]

            if tool_name not in self.tools:
                return f"Error: Tool '{tool_name}' not found"

            # Execute tool
            result = self.tools[tool_name](args_str)
            return str(result)

        except Exception as e:
            return f"Error executing action: {str(e)}"
```

### Tool Definitions

```python
def search_tool(query: str) -> str:
    """Simulate web search (in production, use real API)."""
    # Mock responses for demonstration
    mock_db = {
        "2024 olympics location": "The 2024 Summer Olympics were held in Paris, France.",
        "capital of france": "The capital of France is Paris.",
        "population of paris": "Paris has a population of approximately 2.2 million."
    }
    return mock_db.get(query.strip('"').lower(), "No results found.")


def calculate_tool(expression: str) -> str:
    """Perform mathematical calculations."""
    try:
        result = eval(expression.strip('"'))
        return str(result)
    except Exception as e:
        return f"Calculation error: {e}"


# Create agent with tools
client = anthropic.Anthropic(api_key="your-api-key")
tools = {
    "search": search_tool,
    "calculate": calculate_tool
}

agent = ReActAgent(client, tools, max_iterations=5)

# Run query
result = agent.run(
    "What is the capital of the country where the 2024 Summer Olympics were held?"
)

print("Answer:", result["answer"])
print("\nTrajectory:")
for step in result["trajectory"]:
    print(f"Thought: {step['thought']}")
    print(f"Action: {step['action']}")
    print(f"Observation: {step['observation']}\n")
```

### LangGraph Implementation

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator

class ReActState(TypedDict):
    query: str
    thoughts: Annotated[list, operator.add]
    actions: Annotated[list, operator.add]
    observations: Annotated[list, operator.add]
    answer: str
    iterations: int

def think_node(state: ReActState) -> ReActState:
    """Generate thought and action."""
    # LLM call to generate thought/action
    # ... (implementation)
    return state

def act_node(state: ReActState) -> ReActState:
    """Execute action and observe result."""
    # Tool execution
    # ... (implementation)
    return state

def should_continue(state: ReActState) -> str:
    """Decide whether to continue loop or end."""
    if state["answer"]:
        return "end"
    if state["iterations"] >= 10:
        return "end"
    return "continue"

# Build graph
workflow = StateGraph(ReActState)
workflow.add_node("think", think_node)
workflow.add_node("act", act_node)
workflow.set_entry_point("think")
workflow.add_edge("think", "act")
workflow.add_conditional_edges(
    "act",
    should_continue,
    {"continue": "think", "end": END}
)

app = workflow.compile()
```

---

## Sample Code

### Complete Working Example

```python
import anthropic
from typing import Dict, Callable, List
import json

class ReActAgent:
    """Full ReAct implementation with tool registry."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.tools = self._register_tools()

    def _register_tools(self) -> Dict[str, Callable]:
        """Register available tools."""
        return {
            "search": self._search,
            "calculate": self._calculate,
            "get_weather": self._get_weather
        }

    def _search(self, query: str) -> str:
        """Mock search tool."""
        db = {
            "eiffel tower height": "The Eiffel Tower is 330 meters tall.",
            "mount everest height": "Mount Everest is 8,849 meters tall.",
            "burj khalifa height": "Burj Khalifa is 828 meters tall."
        }
        return db.get(query.lower(), f"No results for: {query}")

    def _calculate(self, expr: str) -> str:
        """Calculate mathematical expression."""
        try:
            return str(eval(expr))
        except:
            return "Calculation error"

    def _get_weather(self, location: str) -> str:
        """Mock weather tool."""
        return f"Weather in {location}: Sunny, 22°C"

    def run(self, query: str, verbose: bool = True) -> str:
        """Run ReAct loop."""
        trajectory = []
        max_iter = 8

        for i in range(max_iter):
            # Build prompt with history
            prompt = self._build_prompt(query, trajectory)

            # Get LLM response
            response = self.client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )

            output = response.content[0].text

            if verbose:
                print(f"\n{'='*50}\nIteration {i+1}\n{'='*50}")
                print(output)

            # Parse output
            if "Answer:" in output:
                answer = output.split("Answer:")[-1].strip()
                return answer

            # Extract thought and action
            thought = ""
            action = ""
            for line in output.split('\n'):
                if line.startswith("Thought:"):
                    thought = line.replace("Thought:", "").strip()
                elif line.startswith("Action:"):
                    action = line.replace("Action:", "").strip()

            # Execute action
            observation = self._execute(action)
            trajectory.append((thought, action, observation))

            if verbose:
                print(f"→ Observation: {observation}")

        return "Max iterations reached."

    def _build_prompt(self, query: str, trajectory: List) -> str:
        """Build prompt with trajectory."""
        tool_desc = "\n".join([f"- {name}" for name in self.tools.keys()])

        prompt = f"""You can use these tools:
{tool_desc}

Respond ONLY in this format:
Thought: [reasoning]
Action: tool_name("argument")

OR when you have the final answer:
Answer: [final answer]

Question: {query}
"""

        for thought, action, obs in trajectory:
            prompt += f"\nThought: {thought}\nAction: {action}\nObservation: {obs}\n"

        return prompt

    def _execute(self, action: str) -> str:
        """Execute tool action."""
        try:
            tool_name = action.split('(')[0].strip()
            arg = action.split('"')[1] if '"' in action else ""

            if tool_name in self.tools:
                return self.tools[tool_name](arg)
            return f"Unknown tool: {tool_name}"
        except Exception as e:
            return f"Execution error: {e}"


# Usage
agent = ReActAgent(api_key="your-key")
answer = agent.run("Which is taller: Eiffel Tower or Burj Khalifa? By how much?")
print(f"\n{'='*50}\nFINAL ANSWER: {answer}\n{'='*50}")
```

---

## Known Uses

### Academic Research
- **Yao et al. (2022):** "ReAct: Synergizing Reasoning and Acting in Language Models"
  - Demonstrated on HotpotQA, FEVER, ALFWorld, WebShop
  - Combined with Chain-of-Thought for best results

### Production Systems
1. **LangChain/LangGraph:** Core agent implementation pattern
2. **AutoGen:** Multi-agent systems with ReAct loops
3. **Haystack:** Agent pipelines with tool integration
4. **ChatGPT Plugins:** Tool-using agents follow ReAct pattern

### Industry Applications
- **Research assistants:** Literature search and synthesis
- **Customer support:** Query databases, retrieve documentation
- **DevOps automation:** Execute commands, check system state
- **Data analysis:** Query databases, perform calculations

---

## Related Patterns

### Extends
- **Chain-of-Thought:** ReAct adds action execution to reasoning

### Composed With
- **Tool Registry Pattern:** Manages available tools
- **State Management:** Tracks conversation and execution history

### Enhanced By
- **Reflexion:** Adds learning/reflection after ReAct cycles
- **Self-Consistency:** Multiple ReAct paths with voting

### Alternatives
- **Pure Tool Use:** Actions without explicit reasoning
- **Pure CoT:** Reasoning without external tools
- **Planner-Executor:** Separates planning from execution

### Leads To
- **Agent Loops:** General pattern of iterative LLM interaction
- **Multi-Agent Systems:** Multiple ReAct agents collaborating

---

## References

1. Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2022). *ReAct: Synergizing reasoning and acting in language models.* arXiv:2210.03629. https://arxiv.org/abs/2210.03629

2. Agent Patterns Documentation. *ReAct Pattern.* https://agent-patterns.readthedocs.io/en/latest/patterns/re_act.html

3. PromptingGuide.ai. *ReAct Prompting.* https://www.promptingguide.ai/techniques/react

4. LangChain. *ReAct Agents.* https://python.langchain.com/docs/modules/agents/agent_types/react

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
