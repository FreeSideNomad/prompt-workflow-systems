# Memory Patterns

## Pattern Name and Classification

**Name:** Memory Patterns (Short-term, Long-term, Working Memory)
**Classification:** State Management Pattern
**Category:** Structural Pattern

---

## Intent

Enable agents to maintain conversation context, accumulate knowledge over time, and recall relevant information to improve coherence and task continuity across interactions.

---

## Also Known As

- Conversational Memory
- Agent Memory
- Context Management
- State Persistence

---

## Motivation

### Problem

Stateless LLM calls have no memory:
- Cannot recall previous messages
- Lose task context between calls
- Cannot learn from past interactions
- Repeat the same mistakes

This makes multi-turn conversations incoherent and prevents learning.

### Solution

Implement memory layers:

```
┌─────────────────────────────────────┐
│ Short-term (Working Memory)         │
│ - Current conversation              │
│ - Recent context (last N messages)  │
└─────────────────────────────────────┘
           ↓ Important info
┌─────────────────────────────────────┐
│ Long-term Memory                    │
│ - Summaries of past conversations   │
│ - Key facts and preferences         │
│ - Learned patterns                  │
└─────────────────────────────────────┘
```

---

## Structure

### Memory Types

1. **Short-term (Working) Memory**
   - Recent conversation messages
   - Current task context
   - Bounded by token limits

2. **Long-term Memory**
   - Summaries of past sessions
   - Persistent facts and preferences
   - Stored in database/vector store

3. **Entity Memory**
   - Information about specific entities
   - Structured knowledge graphs

---

## Implementation

### Short-term Memory (Buffer)

```python
# Complete working example demonstrating short-term buffer memory
# Full implementation: code/examples/13-memory-patterns/basic_memory_patterns.py

from typing import List, Dict
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

from common import create_client


class ConversationBuffer:
    """Simple message buffer for short-term memory."""

    def __init__(self, max_messages: int = 10):
        self.messages: List[Dict[str, str]] = []
        self.max_messages = max_messages

    def add_message(self, role: str, content: str):
        """Add message to buffer."""
        self.messages.append({"role": role, "content": content})

        # Keep only recent messages
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_messages(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.messages

    def clear(self):
        """Clear buffer."""
        self.messages = []


class MemoryAgent:
    """Agent with conversation memory."""

    def __init__(self):
        self.client = create_client()
        self.memory = ConversationBuffer(max_messages=6)

    def chat(self, user_message: str) -> str:
        """Chat with memory."""
        print(f"\n[User]: {user_message}")

        # Add user message to memory
        self.memory.add_message("user", user_message)

        # Build context from memory
        conversation = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.memory.get_messages()
        ])

        prompt = f"""You are a helpful assistant with memory of the conversation.
Continue the conversation naturally.

Conversation history:
{conversation}

Respond as the assistant:"""

        response = self.client.complete(prompt=prompt, temperature=0.7, max_tokens=512)

        # Add assistant response to memory
        self.memory.add_message("assistant", response)

        print(f"[Assistant]: {response}")
        return response


# Example usage
if __name__ == "__main__":
    agent = MemoryAgent()

    agent.chat("Hi, my name is Alice.")
    agent.chat("I love pizza and hiking.")
    agent.chat("What's my name?")
    agent.chat("What do I like to do?")

    print("\nMemory buffer contains last 6 messages")
```

---

### Long-term Memory (Summarization)

```python
# Complete working example demonstrating summarization memory
# Full implementation: code/examples/13-memory-patterns/basic_memory_patterns.py

from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()
from common import create_client


class SummarizingMemory:
    """Compress old messages into summaries."""

    def __init__(self, max_messages: int = 6):
        self.client = create_client()
        self.messages: List[Dict[str, str]] = []
        self.summary: str = ""
        self.max_messages = max_messages

    def add_message(self, role: str, content: str):
        """Add message and summarize if needed."""
        self.messages.append({"role": role, "content": content})

        if len(self.messages) > self.max_messages:
            print("\n[Memory]: Buffer full, creating summary...")
            # Summarize old messages
            self.summary = self._create_summary()
            # Keep only recent messages
            self.messages = self.messages[-3:]
            print(f"[Memory]: Summary created: {self.summary[:60]}...")

    def _create_summary(self) -> str:
        """Create summary of conversation history."""
        conversation = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.messages[:-3]
        ])

        prompt = f"""Summarize this conversation, preserving key facts and context:

{conversation}

Provide a concise summary (2-3 sentences):"""

        response = self.client.complete(prompt=prompt, temperature=0.3, max_tokens=300)
        return response.strip()

    def get_context(self) -> str:
        """Get full context (summary + recent msgs)."""
        context = ""
        if self.summary:
            context = f"Previous conversation summary:\n{self.summary}\n\n"

        context += "Recent conversation:\n"
        context += "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.messages
        ])

        return context


# Example usage
if __name__ == "__main__":
    memory = SummarizingMemory(max_messages=6)

    conversations = [
        ("user", "I'm planning a trip to Paris"),
        ("assistant", "That sounds exciting! When?"),
        ("user", "In June, for 2 weeks"),
        ("assistant", "Great! What interests you?"),
        ("user", "Museums and good restaurants"),
        ("assistant", "I can help with that!"),
        ("user", "Also, I'm vegetarian"),
        ("assistant", "I'll focus on vegetarian options"),
    ]

    for role, content in conversations:
        memory.add_message(role, content)

    print("\nFinal context (with summary):")
    print(memory.get_context())
```

---

### Entity Memory

```python
# Simplified for illustration
# Full implementation: code/examples/13-memory-patterns/basic_memory_patterns.py

class EntityMemory:
    def __init__(self, client):
    def extract_entities(self, conversation: str):
        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
    def get_entity_info(self, entity_name: str) -> Dict[str, str]:
    def get_context_for_entities(self, entities: List[str]) -> str:
        context = "Known information:\n"
        for entity in entities:
            info = self.get_entity_info(entity)
```

---

### LangChain Memory

```python
from langchain.memory import ConversationBufferMemory
from langchain.memory import ConversationSummaryMemory
from langchain_anthropic import ChatAnthropic
from langchain.chains import ConversationChain

llm = ChatAnthropic(model="claude-sonnet-4-5")

# Buffer memory
memory = ConversationBufferMemory()
chain = ConversationChain(llm=llm, memory=memory)

chain.predict(input="Hi, I'm Alice")
chain.predict(input="What's my name?")
# "Your name is Alice"

# Summary memory (for longer conversations)
summary_memory = ConversationSummaryMemory(llm=llm)
long_chain = ConversationChain(llm=llm, memory=summary_memory)
```

---

## LangGraph Checkpointing

```python
from langgraph.graph import StateGraph
from langgraph.checkpoint.sqlite import SqliteSaver

# Define state
class State(TypedDict):
    messages: List[str]
    user_info: Dict[str, str]

# Create graph with persistence
memory = SqliteSaver.from_conn_string(":memory:")

graph = StateGraph(State)
# ... add nodes ...

app = graph.compile(checkpointer=memory)

# Run with thread_id for persistence
config = {"configurable": {"thread_id": "user-123"}}
app.invoke({"messages": ["Hi"]}, config)
app.invoke({"messages": ["What did I say?"]}, config)
# Remembers previous messages
```

---

## Implementation Variations

Memory patterns can be implemented in several different ways, each suited to different application requirements and constraints. Understanding when to use each variation helps you design systems that balance performance, cost, and capability.

### Episodic vs Semantic Memory

Drawing inspiration from cognitive psychology, agent memory systems increasingly distinguish between episodic and semantic memory. This distinction, popularized by the CoALA (Cognitive Architectures for Language Agents) framework, provides a powerful organizing principle for long-term memory.

**Episodic memory** stores sequences of past actions and experiences—the "how" of accomplishing tasks. When an agent successfully resolves a complex customer issue through a specific sequence of steps, that entire episode becomes a memory. In practice, episodic memory is often implemented through few-shot example prompting, where the agent retrieves relevant past experiences and includes them as examples in the prompt. This helps the agent learn from experience, adapting its behavior based on what worked before in similar situations.

**Semantic memory**, in contrast, stores structured factual knowledge—the "what" of the world. This includes user preferences, extracted facts about entities, and generalized rules. Implementation typically involves using an LLM to extract information from conversations, storing it in a structured format, and retrieving it in future conversations to insert into the system prompt. A customer support agent might store in semantic memory that "User Alice prefers Python libraries over JavaScript" or "Company XYZ's account renewal date is March 15th."

The choice between these approaches depends on your application needs. Use episodic memory when the agent needs to learn procedures and patterns from past interactions—like a coding assistant that remembers successful debugging workflows. Use semantic memory when the agent needs to accumulate and recall discrete facts—like a personal assistant that remembers dietary restrictions or communication preferences. Many production systems implement both, creating a richer cognitive architecture.

### Buffer-Based vs Database-Backed Memory

The simplest memory implementation stores recent messages in an in-memory buffer. This works well for short sessions where conversation context fits comfortably within token limits. The ConversationBuffer pattern shown earlier exemplifies this approach—fast, simple, with no external dependencies. However, buffers are ephemeral; they disappear when the process ends, making them unsuitable for applications that need persistence across sessions.

Database-backed memory solves this limitation by persisting conversation state to external storage. LangGraph's checkpointing system demonstrates this pattern effectively. For development, you might use SqliteSaver to store state in a local file. For production, PostgresSaver or RedisSaver provide the reliability and performance needed for multi-user systems. Redis-backed memory offers sub-millisecond latency for read and write operations, crucial for real-time conversational applications. PostgreSQL provides robust querying capabilities and transaction support, valuable when you need to analyze conversation patterns or ensure data consistency.

Choose buffer-based memory for short-lived, single-session interactions where simplicity matters most—like a command-line tool that helps with a specific task then exits. Choose database-backed memory when conversations span multiple sessions, when multiple users need isolated memory spaces (using thread IDs), or when you need to analyze historical interactions. The overhead of database operations adds latency (typically 5-50ms per checkpoint), but this cost is negligible compared to LLM inference time in most applications.

### Summarization-Based vs Retrieval-Based Memory

As conversations grow longer, they eventually exceed token limits. Two strategies handle this: compression through summarization or selective retrieval through vector search.

Summarization-based memory, as shown in the SummarizingMemory implementation, periodically condenses old messages into natural language summaries. When the buffer fills, the system asks the LLM to summarize earlier messages, keeps the summary, and discards the originals. This approach maintains a chronological narrative of the conversation while staying within token limits. The advantage is that summaries preserve temporal relationships and can capture subtle conversational dynamics. The disadvantage is information loss—details mentioned once may disappear in successive summarizations, and you pay LLM costs for each summarization step.

Retrieval-based memory stores all messages (or facts extracted from them) in a vector database. When processing a new query, the system retrieves only the most semantically relevant past messages. This works particularly well for long-running agents where earlier conversations might suddenly become relevant. A coding assistant might retrieve a conversation from three weeks ago when the user mentions a similar bug pattern. The retrieval approach preserves all information indefinitely and retrieves only what's relevant, minimizing token usage. However, it requires vector database infrastructure and can miss important context if retrieval doesn't surface the right memories.

In practice, hybrid approaches work best: maintain a buffer of very recent messages (always relevant), use summarization for medium-term context (past hour or session), and use retrieval for long-term memory (across sessions). This three-tier approach balances completeness, cost, and relevance.

---

## Consequences

### Benefits
- **Coherence:** Maintains conversation context
- **Personalization:** Remembers user preferences
- **Learning:** Accumulates knowledge over time
- **Continuity:** Resumes tasks across sessions

### Drawbacks
- **Token usage:** Context grows with history
- **Latency:** Retrieving/processing memory takes time
- **Complexity:** Managing multiple memory layers
- **Privacy:** Storing conversation data

---

## Trade-off Analysis

Memory patterns introduce significant architectural complexity to agent systems. Understanding the practical implications helps you make informed decisions about when and how to implement them.

### Performance Implications

Memory operations add latency to every interaction. In-memory buffers are fast—typically under 1ms to retrieve conversation history. Database-backed checkpointing adds 5-50ms depending on the backing store, with Redis at the low end and network-attached PostgreSQL at the high end. Vector-based retrieval can add 100-500ms for embedding generation and similarity search. Summarization requires an additional LLM call, adding 500-2000ms.

These latencies compound. An agent using database checkpointing, episodic memory retrieval, and dynamic summarization might add 1-2 seconds per turn—noticeable in real-time conversations. Production systems mitigate this through parallelization (retrieve memories while generating embeddings), caching (semantic caching for repeated queries), and lazy loading (retrieve memories only when needed).

Throughput also suffers. Each memory operation consumes system resources—database connections, vector search compute, LLM API quota. A naive implementation might serialize these operations, processing one conversation turn at a time. Production systems use connection pooling, batch operations, and async I/O to maintain high throughput under load.

### Cost Considerations

Memory patterns directly impact operational costs through multiple channels. Token costs grow linearly with conversation length—a 10-turn conversation with full history might use 5,000 tokens per turn, while a buffer-limited implementation uses only 1,000 tokens. Over millions of interactions, this difference becomes financially significant.

Database storage costs accumulate over time. Storing full conversation histories for all users can generate terabytes of data. A customer support system with 100,000 monthly active users, averaging 20 conversations per user with 50 messages each, stores 100 million messages monthly. At typical database prices, this can cost thousands of dollars per month just for storage, not counting I/O operations.

Embedding costs for retrieval-based memory add up quickly. Generating embeddings for every message to enable semantic retrieval might cost $0.0001 per message (using typical embedding API pricing). For the same customer support system, that's $10,000 monthly just for embeddings. Self-hosted embedding models reduce this cost dramatically but require infrastructure management.

The cost-benefit calculation depends heavily on your application. A personal productivity assistant used by hundreds of users might justify full memory persistence. A viral consumer chatbot serving millions of casual users might use minimal memory (last 5 messages only) to control costs.

### Maintenance Burden

Memory systems introduce operational complexity that engineering teams must maintain. Database-backed memory requires schema migrations, backup procedures, and monitoring. When you need to add a new field to conversation state, you must migrate existing data. When a database fails, you need recovery procedures.

Debugging memory-enabled agents becomes significantly more complex. An agent that behaves incorrectly might be responding to a memory from three weeks ago that seems irrelevant. Reproducing bugs requires replaying entire conversation histories. Production systems need tooling to inspect memory state, visualize what the agent "knows," and manually edit memories when they contain errors.

Privacy and compliance introduce another maintenance dimension. Storing conversation data raises GDPR, CCPA, and other privacy concerns. You need mechanisms for users to view their data, delete it, and export it. You need retention policies to automatically purge old conversations. Medical and financial applications face additional regulatory requirements about data handling.

### When NOT to Use This Pattern

Not every agent needs memory. Single-turn question answering requires no memory—each query is independent. When the LLM's context window comfortably fits all necessary context (e.g., a code review tool that receives one file at a time), memory adds unnecessary complexity.

Avoid memory when privacy concerns outweigh benefits. Some users explicitly don't want agents remembering their interactions. Medical consultation tools might deliberately forget conversations unless explicitly saved. Financial advice applications might avoid memory to prevent data breach liability.

Skip memory when the cost doesn't justify the value. A marketing chatbot that handles simple FAQ queries probably doesn't need to remember that a user asked about pricing last week. The infrastructure, maintenance, and token costs of memory might exceed any engagement benefit.

Finally, consider whether you're solving the right problem. If users complain that your agent "doesn't remember anything," the real issue might be that your agent doesn't extract and use information from earlier in the same conversation—a prompting problem, not a memory architecture problem. Start simple, add memory only when you've validated that it solves a real user need.

---

## Known Uses

Memory patterns appear throughout production AI systems, from consumer applications to enterprise platforms. Understanding how real systems implement memory provides valuable insights for your own designs.

### ChatGPT and Claude

OpenAI's ChatGPT introduced conversation history early, maintaining context within a conversation thread. In 2024, ChatGPT added a "Memory" feature that persists facts across conversations—a form of semantic long-term memory. Users can explicitly tell ChatGPT to remember something, or the system automatically extracts preferences from conversations. This memory informs future conversations, even weeks later.

Anthropic's Claude implements conversation history within threads but deliberately avoids cross-conversation memory in the main product, emphasizing privacy and user control. Claude's context window—up to 200K tokens—reduces the need for summarization in many use cases, keeping full conversation history in context rather than compressing it.

### LangChain and LangGraph

LangChain's memory module provides multiple implementations suited to different needs. ConversationBufferMemory stores all messages, ideal for short conversations. ConversationSummaryMemory periodically summarizes older messages using an LLM call. ConversationEntityMemory tracks facts about specific entities mentioned in conversation, building a knowledge graph over time. These abstractions allow developers to swap memory implementations without changing application code.

LangGraph takes a different approach with checkpointing. Rather than memory being a separate module, the entire graph state persists at each super-step. This enables time-travel debugging (replay from any checkpoint), human-in-the-loop workflows (pause for approval), and fault tolerance (restart from last successful step). Production systems use PostgresSaver or RedisSaver to persist checkpoints across server restarts and scale across multiple workers.

### Replit and Cursor

Replit's AI coding assistant remembers user preferences about libraries and frameworks. If you consistently use Python with FastAPI, Replit's agent will suggest FastAPI solutions by default. This episodic learning—observing patterns in your coding behavior—creates a personalized experience. The implementation likely combines usage analytics with explicit preference storage.

Cursor, another AI-first code editor, maintains memory of your codebase changes over time. When you ask about a function, Cursor can recall when you last modified it, what changes you made, and why (if you provided context). This temporal memory of code evolution helps the agent provide more relevant suggestions.

### Enterprise Customer Support

Salesforce's Agentforce, deployed by companies like Fisher & Paykel, uses memory to handle customer support queries. The system maintains conversation history within a support session and retrieves relevant past cases from a knowledge base. When a customer contacts support, Agentforce retrieves their previous interactions, current account status, and similar resolved cases. This multi-layered memory (session context + customer history + case database) enables personalized, informed responses.

Similarly, Shopify's Sidekick chatbot uses memory to maintain context about a merchant's store. When a merchant asks about order fulfillment, Sidekick knows which products are in stock, which shipping integrations are configured, and what questions the merchant asked yesterday about inventory management. This state awareness transforms generic chatbot responses into actionable, context-specific guidance.

### DoorDash Delivery Support

DoorDash's delivery support agent for "Dashers" (delivery drivers) implements sophisticated memory management. When a Dasher reports a problem, the system first condenses the current conversation to understand the core issue, then searches for similar resolved cases from the past, and finally generates a response grounded in both current context and historical solutions. This pattern combines short-term memory (current conversation), episodic memory (past similar cases), and semantic memory (general troubleshooting knowledge).

### Redis and Vector Databases

Infrastructure providers have built specialized memory backends for agent systems. Redis offers langgraph-checkpoint-redis for ultra-low-latency persistence, achieving sub-millisecond read/write times. This performance makes Redis ideal for real-time conversational agents where every millisecond of latency matters.

Vector database providers like Pinecone, Weaviate, and Qdrant serve as long-term semantic memory for agent systems. These databases store millions of conversation snippets, user preferences, and extracted facts, retrieving the most relevant memories in under 100ms. Production deployments often combine Redis for hot, recent memory and vector databases for cold, historical memory.

### Personal Productivity Assistants

Tools like Motion, Reclaim, and calendar assistants use memory extensively. They remember your meeting preferences (morning vs afternoon), your working hours across time zones, your typical meeting duration for different types of calls, and which colleagues you meet with regularly. Over time, the assistant learns patterns and proactively suggests scheduling decisions aligned with your preferences. This learning relies on both episodic memory (observing your past scheduling choices) and semantic memory (storing explicit preferences you've stated).

### Research and Academic Systems

Recent research systems demonstrate advanced memory architectures. The Agent Workflow Memory system (Yu et al., 2025) implements a multi-tiered memory system inspired by human cognition. MemGPT introduces virtual memory management for agents, treating LLM context like RAM and external storage like a hard drive, paging relevant memories in and out of context as needed.

These examples illustrate that memory is not a single pattern but a family of techniques, each addressing different aspects of agent state management. Production systems typically combine multiple memory types, creating layered architectures that balance immediate context, recent history, and long-term knowledge.

---

## Related Patterns

Memory patterns rarely stand alone. They compose with and relate to other agent patterns, creating richer system capabilities. Understanding these relationships helps you build more sophisticated architectures.

### Memory and Vector Store RAG

Vector Store RAG can be understood as a form of semantic long-term memory. Rather than storing conversation snippets, RAG stores domain knowledge—documentation, past support tickets, research papers. The retrieval mechanism is identical: embed a query, search for similar vectors, retrieve top-k results.

Many production systems blur the line between memory and RAG. A customer support agent might maintain three memory layers: (1) current conversation buffer, (2) user's past conversations retrieved from a vector store, and (3) relevant documentation retrieved from a knowledge base. The architecture is the same—vector retrieval—but the content differs.

This suggests a design pattern: implement a unified retrieval interface that can query multiple vector stores—one for conversation history, one for documentation, one for past successful resolutions. The agent receives a rich context blending its "memories" with external knowledge, making more informed decisions.

### Memory and Routing

Routing patterns (directing queries to specialized sub-agents) interact interestingly with memory. Should memory be global (shared across all sub-agents) or local (each sub-agent has its own memory)?

Global memory ensures consistency—if the user mentions their preference once, all sub-agents know it. However, global memory can become cluttered with specialist context that's irrelevant to most sub-agents. Local memory keeps each specialist focused on its domain but risks asking users to repeat information.

Production systems often implement hierarchical memory: a shared "core" memory containing user identity, preferences, and conversation flow, plus specialist memory for each sub-agent containing domain-specific context. The routing layer decides which memories to activate based on the query.

### Memory and Reflexion

The Reflexion pattern—where agents reflect on failures and improve their approach—relies fundamentally on memory. Without memory, the agent cannot recall what it tried before or why it failed. Reflexion adds a specific memory type: error traces and their analyses.

A Reflexion-enabled agent maintains episodic memory of failed attempts, semantic memory of learned heuristics ("avoid approach X for problem type Y"), and meta-cognitive memory (awareness of its own limitations). This multi-layered memory enables genuine learning from experience, not just context maintenance.

### Evolution Path: Simple to Complex

Memory patterns follow a natural progression from simple to complex, allowing you to start minimal and add sophistication as needed.

**Level 1: Stateless**—Each interaction is independent. Suitable for single-shot Q&A, classification tasks, or when the LLM's context window contains all necessary information.

**Level 2: Session Buffer**—Maintain recent conversation history in memory during a session. Discard when the session ends. This handles most multi-turn conversations and is trivial to implement (see ConversationBuffer example).

**Level 3: Persistent Buffer**—Store conversation history in a database, resume across sessions. Users can return hours or days later and continue where they left off. Requires database infrastructure but uses standard patterns.

**Level 4: Summarization**—When conversations grow long, summarize older messages to stay within token limits while maintaining continuity. Adds LLM calls for summarization but supports indefinitely long conversations.

**Level 5: Retrieval-Based Memory**—Store all conversation history, retrieve only relevant snippets using vector search. Scales to very long conversation histories and multiple simultaneous conversation threads per user.

**Level 6: Structured Memory**—Extract entities, facts, and relationships into a knowledge graph or structured database. Query this structured memory alongside conversational memory. Enables complex reasoning about accumulated knowledge.

**Level 7: Cognitive Architecture**—Implement episodic, semantic, and working memory as distinct systems, with meta-cognitive processes managing what to remember and forget. This mirrors human memory organization and supports advanced learning and adaptation.

Most applications need only Levels 2-4. Advanced research systems and long-running personal assistants might justify Levels 5-7. Start at the simplest level that meets your requirements, and increase complexity only when you have evidence it's necessary.

### Alternative Patterns

When developers think "memory," they often mean several distinct capabilities that might be better addressed by alternative patterns.

If you need to give the agent access to a large knowledge base, consider **Vector Store RAG** instead of memory. RAG retrieves relevant documents on-demand rather than trying to "remember" everything.

If the agent needs to maintain state across a multi-step workflow, consider **Sequential Workflow** patterns with explicit state passing rather than relying on conversation memory. This makes the workflow more debuggable and testable.

If you're trying to give the agent "knowledge" about how to perform tasks, consider the **Skills Pattern**—explicitly defined tools and capabilities—rather than hoping it learns from episodic memory. Structured skills are more reliable than learned behaviors.

Memory is powerful, but it's not the solution to every state management challenge. Choose the pattern that most directly addresses your specific requirements.

---

## Related Patterns

- **Vector Store RAG:** Semantic memory retrieval
- **Reflexion:** Uses memory of past attempts
- **Sequential Workflow:** Maintains state across steps

---

## References

1. Yu et al. *Agent Workflow Memory.* ArXiv, 2025.
2. LangChain. *Memory.* https://python.langchain.com/docs/modules/memory
3. LangGraph. *Checkpointing.* https://langchain-ai.github.io/langgraph/how-tos/persistence/

---

*Pattern documented: 2025-10-19*
