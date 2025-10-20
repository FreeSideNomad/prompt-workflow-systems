# Prompt Patterns Research - Identified from Literature

## Overview

This document catalogs prompt and agent workflow patterns identified from academic and industry sources. These patterns will be documented in GoF (Gang-of-Four) format in subsequent research outputs.

---

## Pattern Categories

### 1. Prompting Technique Patterns (White et al. 2023)

Based on "A Prompt Pattern Catalog to Enhance Prompt Engineering with ChatGPT"

**Source:** `/sources/white_2023_prompt_pattern_catalog.md`

#### Input Semantics Patterns
1. **Meta Language Creation**

#### Output Customization Patterns
2. **Output Automater**
3. **Persona**
4. **Visualization Generator**
5. **Recipe**
6. **Template**

#### Error Identification Patterns
7. **Fact Check List**
8. **Reflection**

#### Prompt Improvement Patterns
9. **Question Refinement**
10. **Alternative Approaches**
11. **Cognitive Verifier**
12. **Refusal Breaker**

#### Interaction Patterns
13. **Flipped Interaction**
14. **Game Play**
15. **Infinite Generation**

#### Context Control Patterns
16. **Context Manager**

---

### 2. Reasoning Structure Patterns

#### Chain-Based Patterns

**17. Chain-of-Thought (CoT)**
- **Source:** Wei et al. 2022 (`/sources/wei_2022_chain_of_thought.md`)
- **References:** https://arxiv.org/abs/2201.11903
- **Description:** Generates series of intermediate reasoning steps to improve complex reasoning
- **Method:** Few-shot prompting with chain of thought demonstrations
- **Applications:** Mathematical reasoning, logical problems, commonsense reasoning

**18. Multimodal Chain-of-Thought**
- **Source:** PromptingGuide.ai
- **Description:** Extension of CoT for multimodal inputs (text + images)

#### Tree-Based Patterns

**19. Tree-of-Thoughts (ToT)**
- **Source:** Yao et al. 2023 (`/sources/yao_2023_tree_of_thoughts.md`)
- **References:** https://arxiv.org/abs/2305.10601
- **Description:** Deliberate search in trees of thoughts for problem-solving
- **Method:** Branching decision paths, exploration and backtracking
- **Applications:** Planning, search problems, creative problem-solving

#### Graph-Based Patterns

**20. Graph-of-Thoughts (GoT)**
- **Source:** Yao et al. 2024 - Demystifying paper
- **References:** https://arxiv.org/abs/2401.14295
- **Description:** Complex, interconnected reasoning structures
- **Method:** Nodes represent reasoning states, edges represent transitions
- **Applications:** Complex problem-solving requiring non-linear reasoning

---

### 3. Agent Action Patterns

**21. ReAct (Reasoning + Acting)**
- **Source:** Yao et al. 2022 (`/sources/yao_2022_react.md`), agent-patterns documentation
- **References:**
  - https://arxiv.org/abs/2210.03629
  - https://agent-patterns.readthedocs.io/en/latest/patterns/re_act.html
- **Description:** Combines reasoning with tool/action execution in a loop
- **Structure:** Thought → Action → Observation cycle
- **Components:**
  - ReActState: Tracks execution state
  - ReActAgent: Manages pattern implementation
  - Tool Provider: Supplies available tools
- **When to Use:** Question answering with information lookup, task automation, multi-step processes
- **Advantages:** Flexible, supports complex tasks, combines reasoning and execution
- **Limitations:** Requires well-defined tools, potential for infinite loops

**22. Reflexion**
- **Source:** agent-patterns documentation
- **References:** https://agent-patterns.readthedocs.io/en/latest/patterns/reflexion.html
- **Description:** Extends ReAct with explicit reflection/learning phase
- **Structure:** Reason → Act → Observe → Reflect → Repeat
- **Components:**
  - ReflexionState: Tracks reflections and insights
  - ReflexionAgent: Implements reflection capabilities
  - max_reflections: Limits reflections per run
- **When to Use:** Complex problem-solving, learning-intensive tasks, error recovery, optimization
- **Advantages:** Continuous improvement, adaptive problem-solving, systematic error correction
- **Limitations:** Computational overhead, depends on reflection prompt quality

**23. Self-Consistency**
- **Source:** Multiple (PromptingGuide.ai, research papers)
- **Description:** Generate multiple reasoning paths and select most consistent answer
- **Structure:**
  1. Chain-of-Thought prompting
  2. Sample diverse paths (multiple runs)
  3. Majority voting
- **When to Use:** Arithmetic, commonsense reasoning, when reliability is critical
- **Advantages:** Improves accuracy, reduces single-path errors
- **Limitations:** Increased computational cost (multiple generations)

---

### 4. Agent Workflow Orchestration Patterns

**24. Planner-Executor-Critic**
- **Source:** LangChain blog, DeepLearning.AI, research on agent patterns
- **References:**
  - https://blog.langchain.com/planning-agents/
  - https://www.deeplearning.ai/the-batch/agentic-design-patterns-part-4-planning/
- **Description:** Three-role architecture separating planning, execution, and review
- **Components:**
  - **Planner:** Generates multi-step plan
  - **Executor:** Executes each step with tools
  - **Critic:** Reviews/revises executor's output
- **Benefits:**
  - Faster execution (planner not consulted after each action)
  - Cost savings (sub-tasks use smaller models)
  - Better performance (explicit planning)
  - Accountability with structured handoffs (can raise accuracy by 36+ points)
- **Trade-offs:** Accuracy vs cost vs latency (task-dependent)

**25. Clarifier-Loop (Evaluator-Optimizer)**
- **Source:** LangChain, agent development patterns
- **Description:** One LLM generates response, another provides evaluation/feedback in a loop
- **Structure:** Writer Agent ↔ Critic Agent
- **When to Use:** Clear evaluation criteria exist, iterative refinement provides value
- **Example:** Document drafting with iterative critique and refinement

**26. Reactive vs Deliberative Agents**
- **Source:** Yu et al. 2025 Survey, agent literature
- **Reactive:**
  - Responds directly to environmental stimuli
  - Fast, low latency
  - Limited planning capability
- **Deliberative:**
  - Engages in explicit planning before action
  - Slower but more robust
  - Better for complex, multi-step tasks

**27. Modular Prompt Packs (Skills)**
- **Source:** Anthropic Skills announcement
- **References:** https://www.anthropic.com/news/skills, https://github.com/anthropics/skills
- **Description:** Folders with instructions, scripts, and resources loaded dynamically
- **Structure:**
  - SKILL.md with YAML frontmatter (name, description)
  - Instructions and examples
  - Optional executable code
- **Characteristics:**
  - Composable: Skills stack automatically
  - Portable: Same format across platforms
  - Efficient: Progressive disclosure (few dozen tokens → full details when needed)
  - Powerful: Can include executable code
- **Examples:** Excel manipulation, PowerPoint generation, PDF handling, brand guidelines

**28. YAML/Markdown Schema-Driven Systems**
- **Source:** Anthropic Skills, md-agent-starter patterns
- **Description:** Use structured YAML/Markdown schemas to define agent behavior
- **Benefits:** Declarative, version-controllable, human-readable, portable

---

### 5. Multi-Agent Collaboration Patterns

**29. Orchestrator-Worker (Supervisor-Worker)**
- **Source:** LangGraph, Anthropic
- **Description:** Central orchestrator delegates tasks to specialized worker agents
- **Structure:**
  - Orchestrator: Breaks down task, delegates sub-tasks, synthesizes results
  - Workers: Specialized agents for specific sub-tasks
- **LangGraph Implementation:** Send API for dynamic worker creation
- **Use Cases:** Complex multi-step pipelines, parallel task execution

**30. Collaboration Pattern (Shared Scratchpad)**
- **Source:** LangGraph multi-agent workflows
- **Description:** Agents collaborate on shared message/state space
- **Characteristics:** All work visible to all agents, shared context
- **Use Cases:** Team-based problem-solving, brainstorming

**31. Sequential Workflow**
- **Source:** CrewAI, LangGraph
- **Description:** Tasks executed in predefined order
- **Characteristics:** Output of one task → input to next
- **Use Cases:** Pipeline processing, staged workflows

**32. Hierarchical Workflow**
- **Source:** CrewAI, AutoGen
- **Description:** Structured hierarchy with supervisors and subordinates
- **Characteristics:** Top-down task decomposition, role-based organization
- **Use Cases:** Enterprise workflows, complex organizational structures

**33. Agent Roles Pattern (AutoGen)**
- **Source:** AutoGen framework
- **Description:** Agents with specialized roles collaborate
- **Examples:** Math expert, chemistry expert, coding specialist
- **Tool Use:** AgentTool for multi-agent workflow orchestration

---

### 6. Memory and State Patterns

**34. Short-Term Memory (Thread-Scoped)**
- **Source:** LangGraph, Redis, MongoDB documentation
- **Description:** Maintains conversation history within a session
- **Implementation:** Checkpointers for state persistence
- **Characteristics:** Like RAM, limited by context window
- **Databases:** Redis checkpoint savers, MongoDB checkpointers

**35. Long-Term Memory (Cross-Session)**
- **Source:** Memory patterns research
- **Description:** Stores user/application data across sessions and threads
- **Implementation:** Vector stores, external databases
- **Characteristics:** Like hard drive, persistent learning
- **Databases:** Redis, MongoDB, Qdrant, Pinecone, FAISS, Weaviate, Chroma

**36. Hierarchical Memory**
- **Source:** Stock-trading workflows research
- **Description:** Layered memory structure
- **Levels:** Short-term, long-term, intermediary (episodic/semantic)
- **Inspiration:** Mirrors human cognition and computer architecture

**37. Vector Store RAG Pattern**
- **Source:** LlamaIndex, Haystack, general RAG literature
- **Description:** Semantic chunking, vectorization, similarity search for retrieval
- **Process:**
  1. Chunk documents semantically
  2. Vectorize chunks
  3. Query vector store for relevant pieces
  4. Feed retrieved context to LLM

---

### 7. Control Flow Patterns

**38. Prompt Chaining**
- **Source:** Anthropic, PromptingGuide.ai
- **Description:** Output of one prompt → input to next
- **Use Cases:** Multi-step transformations, staged processing

**39. Routing**
- **Source:** Anthropic Building Effective Agents
- **Description:** Classify input and route to appropriate handler
- **Use Cases:** Multi-domain systems, specialized agents

**40. Parallelization**
- **Source:** Anthropic, LangGraph
- **Description:** Execute multiple independent operations concurrently
- **Use Cases:** Independent sub-tasks, batch processing

**41. Agent Loop**
- **Source:** General agent patterns
- **Description:** LLM + Loop + Tools pattern
- **Structure:** Think (LLM) → Act (tools) → Observe → Repeat
- **Termination:** Reaches solution or maximum iterations

---

## Patterns to Document in GoF Format

### Priority 1 (Core Patterns):
1. **Chain-of-Thought** - Foundational reasoning pattern
2. **ReAct** - Core agent action pattern
3. **Tree-of-Thoughts** - Advanced reasoning pattern
4. **Planner-Executor-Critic** - Key orchestration pattern
5. **Self-Consistency** - Reliability pattern

### Priority 2 (Agent Workflow Patterns):
6. **Reflexion** - Learning pattern
7. **Clarifier-Loop** - Refinement pattern
8. **Modular Prompt Packs (Skills)** - Modularity pattern
9. **Orchestrator-Worker** - Delegation pattern
10. **Sequential Workflow** - Basic orchestration

### Priority 3 (Specialized Patterns):
11. **Prompt Chaining** - Composition pattern
12. **Routing** - Control flow pattern
13. **Short-Term/Long-Term Memory** - State management
14. **Vector Store RAG** - Knowledge integration
15. **Hierarchical Workflow** - Complex orchestration

---

## Pattern Relationships

### Composition Patterns:
- **Chain-of-Thought** can be combined with **Self-Consistency**
- **ReAct** can be enhanced with **Reflexion**
- **Planner-Executor-Critic** often uses **Chain-of-Thought** for planning
- **Skills** can be combined and stacked

### Evolution Patterns:
- **Chain-of-Thought** → **Tree-of-Thoughts** → **Graph-of-Thoughts** (increasing complexity)
- **ReAct** → **Reflexion** (adding learning capability)
- **Single Agent** → **Multi-Agent** → **Hierarchical Multi-Agent** (scaling)

### Alternative Patterns:
- **Reactive** vs **Deliberative** (speed vs robustness trade-off)
- **Sequential** vs **Parallel** (ordered vs concurrent)
- **Prompt-based** vs **Code-based** workflows (flexibility vs control)

---

## Sources Summary

**Primary Academic Papers:**
- White et al. 2023 - Prompt Pattern Catalog (16 patterns)
- Wei et al. 2022 - Chain-of-Thought
- Yao et al. 2023 - Tree-of-Thoughts
- Yao et al. 2022 - ReAct
- Yao et al. 2024 - Chains, Trees, and Graphs comparison

**Industry Sources:**
- Anthropic - Building Effective Agents, Skills
- LangChain/LangGraph - Multi-agent workflows
- AutoGen - Multi-agent collaboration
- LlamaIndex - Agentic workflows
- Haystack - Agent patterns
- CrewAI - Orchestration patterns

**Pattern Documentation:**
- agent-patterns.readthedocs.io
- PromptingGuide.ai

**Total Patterns Identified:** 41

---

*Last Updated: 2025-10-19*
