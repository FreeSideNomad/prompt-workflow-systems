# Routing Pattern

## Pattern Name and Classification

**Name:** Routing (Semantic Router)
**Classification:** Control Flow Pattern
**Category:** Behavioral Pattern

---

## Intent

Dynamically direct requests to specialized handlers based on semantic classification of intent, enabling modular and scalable multi-capability systems.

---

## Also Known As

- Semantic Router
- Intent Classifier
- Dynamic Dispatcher
- Smart Router

---

## Motivation

### Problem

Complex systems need to handle diverse request types:
- Technical questions → Code assistant
- Creative writing → Content generator
- Data analysis → Analytics engine
- Customer support → Support bot

Using a single monolithic agent leads to:
- Diluted specialization (jack of all trades, master of none)
- Complex prompts (handling all cases)
- Poor performance (context overload)
- Difficult maintenance (one giant prompt)

### Solution

```
User Input → Router (Classifier) → Specialized Handler
                                    ├─ Code Expert
                                    ├─ Writer
                                    ├─ Analyst
                                    └─ Support Agent
```

Router classifies intent and dispatches to appropriate specialist.

---

## Structure

### Components

**Router:**
- Classifies incoming requests
- Maps to appropriate handler
- Falls back to default if ambiguous

**Handlers:**
- Specialized agents/prompts
- Domain-specific expertise
- Independent implementations

**Routes:**
- Intent definitions
- Classification criteria
- Handler mappings

---

## Implementation

```python
from typing import Dict, List, Callable
import anthropic

class Route:
    """Single route definition."""

    def __init__(self, name: str, keywords: List[str], handler: Callable):
        self.name = name
        self.keywords = keywords
        self.handler = handler


class SemanticRouter:
    """Route requests to specialized handlers."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.routes: List[Route] = []
        self.default_handler = None

    def add_route(self, name: str, keywords: List[str], handler: Callable):
        """Register a route."""
        route = Route(name, keywords, handler)
        self.routes.append(route)
        return self

    def set_default(self, handler: Callable):
        """Set default handler for unmatched requests."""
        self.default_handler = handler
        return self

    def classify(self, user_input: str) -> str:
        """Classify user intent using LLM."""
        routes_desc = "\n".join([
            f"- {r.name}: {', '.join(r.keywords)}"
            for r in self.routes
        ])

        prompt = f"""Classify this user request into ONE category:

User request: {user_input}

Available categories:
{routes_desc}

Respond with ONLY the category name."""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=50,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()

    def route(self, user_input: str) -> str:
        """Classify and route to handler."""
        # Classify intent
        intent = self.classify(user_input)

        # Find matching route
        for route in self.routes:
            if route.name.lower() == intent.lower():
                print(f"[Router] Routing to: {route.name}")
                return route.handler(user_input)

        # Fallback to default
        if self.default_handler:
            print(f"[Router] Using default handler")
            return self.default_handler(user_input)

        return "Sorry, I couldn't handle that request."


# Handler functions
def code_handler(request: str) -> str:
    """Handle coding requests."""
    return f"[Code Expert] Processing: {request}"

def writing_handler(request: str) -> str:
    """Handle creative writing."""
    return f"[Writer] Processing: {request}"

def analysis_handler(request: str) -> str:
    """Handle data analysis."""
    return f"[Analyst] Processing: {request}"

def support_handler(request: str) -> str:
    """Handle support requests."""
    return f"[Support] Processing: {request}"


# Usage
router = SemanticRouter(api_key="your-key")

router.add_route(
    "code",
    ["programming", "debug", "implement", "function"],
    code_handler
).add_route(
    "writing",
    ["write", "creative", "story", "essay"],
    writing_handler
).add_route(
    "analysis",
    ["analyze", "data", "statistics", "trends"],
    analysis_handler
).add_route(
    "support",
    ["help", "how to", "question", "explain"],
    support_handler
).set_default(support_handler)

# Test routing
requests = [
    "Debug this Python function",
    "Write a story about AI",
    "Analyze sales trends",
    "How do I use this feature?"
]

for req in requests:
    result = router.route(req)
    print(result)
```

---

## LangChain Implementation

```python
from langchain.schema.runnable import RunnableBranch
from langchain.prompts import ChatPromptTemplate
from langchain_anthropic import ChatAnthropic

llm = ChatAnthropic(model="claude-sonnet-4-5")

# Define specialized chains
code_chain = ChatPromptTemplate.from_template(
    "As a coding expert: {input}"
) | llm

writing_chain = ChatPromptTemplate.from_template(
    "As a creative writer: {input}"
) | llm

# Create router
router = RunnableBranch(
    (lambda x: "code" in x["input"].lower(), code_chain),
    (lambda x: "write" in x["input"].lower(), writing_chain),
    writing_chain  # default
)

# Use router
result = router.invoke({"input": "Debug my code"})
```

---

## Embedding-Based Routing

```python
from numpy import dot
from numpy.linalg import norm

class EmbeddingRouter:
    """Route using semantic embeddings."""

    def __init__(self, client):
        self.client = client
        self.routes: Dict[str, Dict] = {}

    def add_route(self, name: str, examples: List[str], handler: Callable):
        """Add route with example queries."""
        # Compute embedding centroid for examples
        embeddings = [self.get_embedding(ex) for ex in examples]
        centroid = sum(embeddings) / len(embeddings)

        self.routes[name] = {
            "centroid": centroid,
            "handler": handler
        }

    def get_embedding(self, text: str):
        """Get embedding vector (pseudo-code)."""
        # Use embedding API
        return [0.1, 0.2, 0.3]  # Placeholder

    def cosine_similarity(self, a, b):
        """Compute similarity between vectors."""
        return dot(a, b) / (norm(a) * norm(b))

    def route(self, user_input: str) -> str:
        """Route based on embedding similarity."""
        query_embedding = self.get_embedding(user_input)

        # Find most similar route
        best_match = None
        best_score = -1

        for name, route_info in self.routes.items():
            score = self.cosine_similarity(
                query_embedding,
                route_info["centroid"]
            )
            if score > best_score:
                best_score = score
                best_match = name

        if best_match:
            return self.routes[best_match]["handler"](user_input)

        return "No matching route found."
```

---

## Implementation Variations

The Routing pattern can be implemented through multiple approaches, each offering distinct trade-offs in terms of accuracy, speed, cost, and complexity. Selecting the right variation depends on your use case requirements, available infrastructure, and the nature of requests you're handling.

### LLM-Based Classification Routing

The most straightforward approach uses the LLM itself to classify incoming requests and determine routing. You present the model with route descriptions and ask it to select the appropriate destination. This method leverages the model's semantic understanding without requiring additional infrastructure like embedding databases or training data. The classification prompt can be remarkably simple: list available routes with brief descriptions, provide the user's query, and ask which route fits best.

This approach excels in scenarios with complex, nuanced routing decisions that benefit from language understanding. When routes overlap semantically or require interpretation of user intent beyond keyword matching, LLM-based classification shines. For example, distinguishing between "I need help debugging Python code" (technical support) and "I want to learn Python debugging" (educational content) requires understanding subtle intent differences that LLMs handle naturally.

The primary trade-off is latency and cost. Every request incurs an additional LLM call before reaching the actual handler, roughly doubling your API costs and adding 200-500ms of classification overhead. For high-volume systems, this multiplier becomes significant. Additionally, classification accuracy depends on prompt quality and route descriptions. Poorly defined routes lead to misclassification, sending users down wrong paths and creating frustrating experiences.

### Embedding-Based Semantic Routing

A more sophisticated approach computes vector embeddings for both route definitions and incoming queries, then routes based on cosine similarity. During setup, you define routes with example queries representing each category. The system embeds these examples and computes a centroid vector for each route. When new queries arrive, you embed them and calculate similarity to all route centroids, selecting the highest-scoring match.

This method offers superior speed compared to LLM classification since embedding generation and similarity calculations are dramatically faster than full LLM inference. Latency typically drops to 50-100ms for the routing decision. The approach also provides more deterministic behavior; identical queries always route identically, unlike LLM classification which can vary between calls due to sampling.

The Semantic Router library by Aurelio Labs exemplifies this approach, providing production-ready infrastructure for embedding-based routing. Their benchmarks show sub-100ms routing decisions with accuracy comparable to LLM classification for well-defined routes. The system handles 10,000+ routes efficiently, making it suitable for enterprise applications with extensive route tables.

However, embedding-based routing requires upfront infrastructure: an embedding model (OpenAI, Cohere, or open-source alternatives), potentially vector storage for large route tables, and calibration effort to define representative examples for each route. The method struggles with novel queries that don't semantically align with any training examples, sometimes routing poorly where an LLM might infer correct intent from context.

### Hybrid Approaches: Rule-Based + LLM

Production systems often combine simple rule-based routing for obvious cases with LLM-based routing for ambiguous requests. The system first checks for explicit routing signals—keywords, patterns, or structured input—and only invokes the LLM when uncertainty exceeds a threshold. This hybrid strategy optimizes for both speed and accuracy.

Consider a customer support bot: queries containing phrases like "order number" or "tracking ID" get routed directly to order status handlers via regex matching. Queries matching "refund" or "return" route to the returns team. Only queries lacking clear signals fall through to LLM classification. This fast-path optimization handles 60-70% of requests without LLM calls, dramatically reducing costs and latency while maintaining high accuracy for the remaining ambiguous cases.

Research shows hybrid systems achieve accuracy within 2% of pure LLM routing while reducing latency by 50% and costs by 60-70%. The complexity trade-off involves maintaining both rule sets and LLM prompts, requiring more comprehensive testing to ensure the two systems agree on boundary cases. When rules and LLM disagree on correct routing, you'll need conflict resolution strategies and ongoing calibration as request patterns evolve.

---

## Consequences

### Benefits
- **Specialization:** Each handler is domain-expert
- **Scalability:** Add new routes without modifying existing
- **Maintainability:** Isolated handler logic
- **Performance:** Smaller, focused prompts

### Drawbacks
- **Classification errors:** May route incorrectly
- **Latency:** Extra classification step
- **Overlap handling:** Ambiguous requests difficult
- **Cold start:** Requires good route definitions

---

## Trade-off Analysis

Implementing routing in production LLM applications involves navigating a complex landscape of performance, cost, and reliability considerations. Understanding these trade-offs helps you make informed architectural decisions and set appropriate expectations.

### Performance and Latency Implications

Routing introduces an unavoidable latency penalty since classification must complete before handler execution begins. This sequential dependency means your total response time equals classification_time + handler_time + overhead. For LLM-based routing, classification adds 200-800ms depending on model choice and prompt complexity. Embedding-based approaches reduce this to 50-150ms but require additional infrastructure.

The latency impact compounds in user-facing applications where responsiveness determines user satisfaction. Research on user experience indicates that delays beyond 1 second significantly impact perceived performance. If your handler takes 2 seconds and routing adds 500ms, you've crossed into frustrating territory. This pressure drives optimization efforts: caching routing decisions for repeated queries, using faster classification models, or implementing predictive pre-routing for likely queries.

Throughput considerations matter for high-volume systems. If routing takes 300ms and you have one classification endpoint, you're limited to roughly 200 classifications per minute. Handling 10,000 requests per minute requires 50 parallel classification workers. While this scales horizontally, it introduces cost and coordination complexity. Embedding-based routing scales more favorably since similarity calculations are cheaper than LLM inference, but you still need infrastructure to handle the load.

### Accuracy and Error Implications

Routing errors create cascading failures. A misclassified query reaches the wrong handler, which either fails to answer or provides incorrect information. Users experience these errors as the system "not understanding" them, eroding trust. Unlike traditional software errors that surface as exceptions, routing errors manifest as semantic failures that are harder to detect and debug.

Measuring routing accuracy requires ground-truth datasets of correctly labeled queries. Production systems typically achieve 85-95% accuracy with well-designed routes, but this varies dramatically by domain and route definition quality. Overlapping routes—like "billing question" versus "payment question"—increase confusion. Ambiguous queries push even sophisticated systems toward random guessing.

The error recovery challenge is particularly acute. When routing fails, how do you detect and correct it? Some systems implement confidence thresholds: if classification confidence falls below a threshold, route to a generalist handler or request clarification from users. Others monitor handler success rates; if the technical support handler frequently fails to resolve queries, those queries might be misrouted. Implementing these safeguards requires instrumentation, monitoring infrastructure, and thoughtful fallback strategies.

### Cost Structure

Routing's cost structure depends heavily on implementation approach. LLM-based routing approximately doubles your API costs since every request requires two LLM calls (classification + handling). For a system processing 100,000 requests monthly at $0.01 per request, routing adds $1,000 monthly. At scale, these costs demand attention.

Optimization strategies include using cheaper models for classification (Claude Haiku instead of Opus), aggressive caching of routing decisions, or switching to embedding-based approaches. Embeddings have higher upfront costs (infrastructure, setup) but much lower marginal costs. Once built, embedding-based routing might cost $0.0001 per classification versus $0.005 for LLM classification—a 50x difference at scale.

The hidden costs involve development and maintenance. Building robust routing requires comprehensive route definition, testing across diverse queries, and ongoing calibration as new route types emerge. Teams typically invest 2-4 weeks initially building routing infrastructure, then 10-20% of ongoing engineering time maintaining and improving it. This human cost often exceeds API costs in the first year.

### Maintenance and Evolution

Routes aren't static; they evolve as your application's capabilities expand. Adding new routes requires careful consideration of how they interact with existing routes. Will they overlap? Should some queries route to multiple handlers? How do you test that new routes don't disrupt existing routing accuracy?

Production systems need route versioning to enable A/B testing and safe deployment. You might want to test a new route definition on 10% of traffic before full rollout. This requires routing infrastructure that supports multiple simultaneous route tables, traffic splitting, and comparative metrics. The operational complexity resembles feature flag systems in traditional software.

Documentation becomes critical as route tables grow. With 50+ routes, understanding which handler covers which scenarios requires comprehensive documentation. Teams need clarity on route ownership, decision boundaries, and escalation paths when routes fail. This documentation burden grows with route count and represents ongoing maintenance cost.

### When NOT to Use This Pattern

Routing adds complexity that's unjustified for simple applications. If you have only 2-3 capabilities, a single well-prompted handler can often handle branching internally. Don't route for the sake of architectural purity; the overhead must pay for itself through improved specialization.

Similarly, avoid routing when handlers aren't truly specialized. If all routes funnel to the same underlying model with trivially different prompts, you're adding latency without gaining expertise. Routing makes sense when handlers are genuinely different: different models, different knowledge bases, different prompt strategies, or different execution paths.

Latency-critical applications may find routing's overhead unacceptable. If you need sub-200ms responses and can't afford classification delay, consider alternative architectures like parallel multi-handler invocation with result selection, or monolithic handlers that branch internally. The pattern works best when quality and specialization trump raw speed.

---

## Known Uses

The Routing pattern has been widely adopted across production LLM systems, from open-source frameworks to enterprise applications. These real-world implementations demonstrate how routing solves practical problems at scale while revealing common challenges and solutions.

### Aurelio Labs Semantic Router

The Semantic Router library represents the most mature open-source implementation of embedding-based routing. Released in 2024 and actively maintained, it provides production-grade routing infrastructure used by thousands of developers. The library defines routes through example utterances, automatically computes embeddings, and routes queries via semantic similarity. Benchmarks demonstrate sub-100ms routing decisions with accuracy comparable to LLM-based classification for well-defined routes.

Real-world deployments include customer support systems routing queries across billing, technical support, and account management teams. One telecommunications company reported 92-96% routing precision after tuning their route definitions with representative examples. The library's deterministic behavior proved valuable for debugging; unlike LLM classification with inherent randomness, identical queries always route identically, simplifying testing and validation.

The project has expanded to support dynamic routes where route definitions can be updated at runtime, multi-modal routing incorporating image and audio inputs, and hybrid approaches combining semantic similarity with traditional rule-based routing. The active community contributes route definitions for common use cases, reducing cold-start friction for new adopters.

### LangChain RunnableBranch

LangChain's RunnableBranch provides a composable abstraction for routing within LLM chains. The pattern allows developers to define conditional execution paths based on input characteristics, routing different query types to specialized chains. The implementation integrates seamlessly with LangChain's Expression Language (LCEL), enabling declarative routing definitions that read naturally.

Production examples include content generation systems that route short-form requests to concise generation chains while routing long-form requests to comprehensive multi-step chains. Data analysis applications route structured data queries to SQL generation chains while routing natural language insights requests to interpretation chains. The flexibility enables sophisticated workflows where routing serves as decision points in larger orchestration graphs.

The RunnableBranch pattern demonstrates tight integration with the broader LangChain ecosystem, allowing routed chains to share memory, callbacks, and configuration. This composability makes it the default choice for developers already invested in LangChain's architecture.

### Enterprise Customer Support Systems

Multiple Fortune 500 companies have deployed routing-based customer support systems that direct inquiries to specialized AI handlers before potential human escalation. LivePerson's Conversation Builder implements "Routing AI Agents" that conversationally route consumers to appropriate resources. The system analyzes customer intent in real-time, routing billing questions to payment systems, technical issues to troubleshooting agents, and complex problems to human representatives.

One financial services deployment handles hundreds of thousands of monthly interactions across account inquiries, transaction disputes, product questions, and technical support. The routing layer achieves 88% accuracy in initial classification, with confidence-based escalation catching low-confidence classifications before they reach handlers. The system's modular architecture allows independent improvement of routing logic and individual handlers, with dedicated teams owning different route categories.

The production system revealed key design principles: confidence thresholds prevent low-quality routing, fallback paths ensure graceful degradation, and comprehensive logging enables post-hoc analysis of routing decisions. Monitoring dashboards track per-route accuracy, handler success rates, and user satisfaction, creating feedback loops for continuous improvement.

### Multi-Agent Research Systems

Microsoft's AutoGen framework implements routing patterns for multi-agent systems where a coordinator agent routes tasks to specialized worker agents. Research applications include code generation systems routing implementation, testing, and documentation tasks to specialized programming agents. Scientific research assistants route literature search, data analysis, and hypothesis generation to domain-expert agents.

One published case study demonstrated a software development assistant with routes for code search, bug fixing, test generation, and code review. The routing layer achieved 91% accuracy in assigning tasks to appropriate specialists. The multi-agent architecture proved particularly effective for complex tasks requiring diverse expertise; no single agent needed to handle all capabilities, allowing focused optimization of individual specialists.

### 5G Network Management

Academic research published in 2024 demonstrated semantic routing for LLM-assisted management of 5G core networks. The system routes network management intents—configuration changes, performance optimization, fault detection—to specialized handlers with domain expertise. The implementation used Aurelio Labs' Semantic Router for intent classification, achieving enhanced performance in production network environments.

The use case highlights routing in critical infrastructure where reliability is paramount. The researchers emphasized that semantic routing's deterministic behavior (for embedding-based implementations) and explainability supported operational requirements. Network engineers could understand why specific intents routed to particular handlers, crucial for debugging and regulatory compliance.

### Car Sales Chatbot

A production car sales chatbot implementation demonstrates practical routing at moderate scale. The system defines routes for VIN lookup, vehicle search, dealership information, financing questions, and appointment scheduling. Using semantic classification tuned with domain-specific examples, the system achieved 92-96% precision across routes.

The deployment revealed practical considerations: overlapping routes required careful example selection to establish clear boundaries, confidence thresholds prevented misrouting at the cost of some queries requiring clarification, and caching frequent queries reduced classification costs by 40%. The system handles hundreds of daily interactions with routing decisions completing in under 100ms.

### Hybrid Intent Classification Systems

Research into production-grade intent classification introduces hybrid architectures combining SetFit models with LLM-based routing. The system routes high-confidence queries through fast lightweight models while escalating uncertain cases to LLM classification. This uncertainty-based routing achieves accuracy within 2% of pure LLM classification while reducing latency by 50%.

The hybrid approach demonstrates how routing patterns compose; the meta-level decision of "which classifier should handle this query" is itself a routing problem. This recursive application of routing principles highlights the pattern's versatility across abstraction levels.

### Data Clean Rooms and Multi-Tenant Systems

Enterprise data platforms use routing to direct queries from different organizational roles to appropriate data processing pipelines. Analysts and marketers from different brands collaborate within data clean rooms where routing ensures queries access only authorized datasets. The routing layer enforces access control while directing analytical queries, reporting requests, and data export operations to specialized handlers.

This security-critical application of routing demonstrates how the pattern serves purposes beyond pure specialization. Routing becomes an enforcement boundary, ensuring queries cannot access unauthorized resources by directing them only to approved handlers.

---

## Related Patterns

Routing doesn't exist in isolation; it composes with other patterns and represents one approach among several for managing complexity in multi-capability systems. Understanding these relationships helps you architect complete solutions and recognize when routing is—or isn't—the right choice.

### Relationship to Orchestrator-Worker Pattern

Routing and Orchestrator-Worker patterns are frequently confused but serve distinct purposes. Routing makes a single dispatch decision: given a request, which specialized handler should process it? The router doesn't decompose tasks, manage state across multiple steps, or coordinate complex workflows. It simply classifies and delegates.

The Orchestrator-Worker pattern, by contrast, decomposes complex tasks into subtasks distributed across workers. An orchestrator might route the *first* step to an appropriate worker, but it continues managing the workflow, collecting results, and potentially routing subsequent steps differently. Routing is stateless and single-decision; orchestration is stateful and multi-step.

In practice, these patterns often compose. An orchestrator might use routing to select workers for each subtask. A customer service workflow could route the initial query to determine the issue category (routing), then orchestrate a multi-step resolution process (orchestration) specific to that category. Understanding this composition helps you layer patterns appropriately.

### Composition with Prompt Chaining

Routing naturally pairs with prompt chaining (Pattern 11) to create sophisticated workflows. A common architecture routes initial requests to determine task type, then executes type-specific prompt chains. For example, a document processing system might route to identify document type (invoice vs. contract vs. receipt), then execute specialized extraction chains for each type.

This composition enables modular, maintainable systems. The routing layer handles the "what type of work is this?" question while chains handle the "how do we process this type of work?" question. Separating these concerns allows independent evolution; you can improve routing accuracy without touching chains, or optimize a specific chain without affecting routing.

The patterns have complementary strengths. Routing excels at fan-out (one request → many possible handlers) while chaining excels at sequential transformation (input → step1 → step2 → output). Together they enable both branching and sequential processing within a single architecture.

### Alternative: Monolithic Handler with Internal Branching

Before reaching for routing, consider whether a single sophisticated handler could manage branching internally through prompt engineering. Modern frontier models can handle substantial complexity within one prompt: "If this is a coding question, respond with code. If this is a creative request, respond with creative content..." This approach trades routing infrastructure for prompt complexity.

The monolithic approach works surprisingly well for systems with 2-5 capabilities that don't require genuinely different models or knowledge bases. If you're using the same Claude model for all handlers with only prompt variations, internal branching might suffice. The benefits include zero routing latency, no classification errors, and simpler architecture.

However, the monolithic approach degrades at scale. Beyond 5-10 capabilities, prompts become unwieldy and model performance suffers from trying to be everything to everyone. When handlers need genuinely different resources—different models, databases, or execution environments—routing becomes necessary. Additionally, internal branching lacks routing's modularity; testing and improving individual capabilities requires modifying the monolithic prompt, risking unintended impacts on other capabilities.

### Multi-Model Routing

A specialized form of routing addresses model selection: given a query, which LLM should handle it? Simple queries might route to fast, inexpensive models (Claude Haiku, GPT-3.5) while complex queries route to powerful models (Claude Opus, GPT-4). This cost-optimizing pattern reduces expenses dramatically; if 70% of queries can be handled by inexpensive models, you cut costs by 50-70%.

Research into routing strategies for LLM model selection shows this approach achieves near-frontier-model performance at a fraction of the cost. The routing decision becomes critical; misrouting complex queries to weak models produces poor results. Some systems implement cascading: attempt with a weak model, detect failure, retry with a strong model. This fallback strategy balances cost and quality.

### Evolution from Simple to Sophisticated

Most successful routing implementations follow a maturation path:

**Stage 1: Simple Keyword Routing** begins with basic pattern matching. Queries containing "code" route to programming handlers, queries containing "write" route to content generation. This naive approach establishes infrastructure and provides baseline functionality.

**Stage 2: LLM-Based Classification** emerges when keyword routing accuracy proves insufficient. Transitioning to semantic understanding improves accuracy significantly, though it introduces latency and cost. This stage focuses on prompt engineering for classification.

**Stage 3: Embedding-Based Routing** appears when latency and cost become problematic. Implementing semantic similarity routing requires infrastructure investment but pays dividends at scale. Teams iterate on route definitions and example queries to optimize accuracy.

**Stage 4: Hybrid Optimization** combines fast-path keyword routing for obvious cases with embedding or LLM routing for ambiguous queries. This stage adds confidence thresholds, fallback paths, and sophisticated error handling.

**Stage 5: Learned Routing** represents the frontier where machine learning models learn optimal routing from usage patterns. These models incorporate user feedback, handler success rates, and outcome metrics to continuously improve routing decisions. Few production systems reach this sophistication, but it represents the ultimate evolution.

Understanding this progression helps teams avoid premature optimization while providing a roadmap for growth. Start with the simplest routing that works, then upgrade components as clear problems emerge.

### Synergy with Skills Pattern

The Skills pattern organizes capabilities into reusable skill packages that can be loaded dynamically. Routing determines which skills to invoke for a given query. This combination creates flexible, extensible systems where new capabilities (skills) can be added without modifying the routing infrastructure—the router simply gains new routes pointing to new skills.

This architecture appears in personal assistant applications where skills represent integrations (calendar, email, search, etc.) and routing determines which skill satisfies user requests. The separation enables third-party skill development; new skills expose routing metadata (keywords, examples, capabilities) that routing infrastructure consumes automatically.

---

## References

1. Aurelio Labs. *Semantic Router.* https://github.com/aurelio-labs/semantic-router
2. LangChain. *RunnableBranch - How to Route.* https://python.langchain.com/docs/expression_language/how_to/routing
3. Anthropic. *Tool Use.* https://docs.anthropic.com/claude/docs/tool-use
4. ArXiv. *Semantic Routing for Enhanced Performance of LLM-Assisted Intent-Based 5G Core Network Management.* https://arxiv.org/html/2404.15869v1
5. Patronus AI. *AI Agent Routing: Tutorial & Best Practices.* https://www.patronus.ai/ai-agent-development/ai-agent-routing
6. Arize AI. *Best Practices for Building an Agent Router.* https://arize.com/blog/best-practices-for-building-an-ai-agent-router/
7. Red Hat Developer. *LLM Semantic Router: Intelligent Request Routing for Large Language Models.* https://developers.redhat.com/articles/2025/05/20/llm-semantic-router-intelligent-request-routing

---

*Pattern documented: 2025-10-19*
