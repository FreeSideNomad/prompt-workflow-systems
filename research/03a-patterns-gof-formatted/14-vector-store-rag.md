# Vector Store RAG Pattern

## Pattern Name and Classification

**Name:** Vector Store RAG (Retrieval-Augmented Generation)
**Classification:** Knowledge Augmentation Pattern
**Category:** Structural Pattern

---

## Intent

Enhance LLM responses with relevant external knowledge by retrieving contextually similar documents from a vector database, combining retrieval and generation for accurate, grounded answers.

---

## Also Known As

- RAG (Retrieval-Augmented Generation)
- Semantic Search + Generation
- Vector-Enhanced Prompting
- Knowledge-Grounded Generation

---

## Motivation

### Problem

LLMs have limitations:
- **Knowledge cutoff:** No access to recent information
- **Hallucination:** Generate plausible but incorrect facts
- **Domain gaps:** Lack specialized/proprietary knowledge
- **Context limits:** Cannot process entire knowledge bases

### Solution

```
User Query → Embedding → Vector Search → Retrieve Docs →
             LLM(Query + Retrieved Docs) → Grounded Answer
```

**Process:**
1. Embed user query
2. Search vector store for similar documents
3. Retrieve top-k most relevant documents
4. Augment prompt with retrieved context
5. Generate answer grounded in retrieved facts

---

## Structure

### Components

**Vector Store:**
- Stores document embeddings
- Performs similarity search
- Returns relevant documents

**Retriever:**
- Converts queries to embeddings
- Queries vector store
- Ranks and filters results

**Generator:**
- Receives query + retrieved docs
- Generates grounded response
- Cites sources when possible

---

## Implementation

```python
# Complete working example demonstrating RAG with vector search
# Full implementation: code/examples/14-vector-store-rag/basic_vector_store_rag.py

from typing import List, Dict
from dotenv import load_dotenv
import os

load_dotenv()
from common import create_client


class SimpleVectorStore:
    """In-memory vector store using simple embeddings."""

    def __init__(self):
        self.documents: List[str] = []
        self.embeddings: List[List[float]] = []

    def add_documents(self, docs: List[str], embeddings: List[List[float]]):
        """Add documents with their embeddings."""
        self.documents.extend(docs)
        self.embeddings.extend(embeddings)

    def similarity_search(self, query_embedding: List[float], k: int = 3) -> List[str]:
        """Find k most similar documents using cosine similarity."""
        if not self.embeddings:
            return []

        scores = []
        for doc_emb in self.embeddings:
            # Cosine similarity
            dot_product = sum(q * d for q, d in zip(query_embedding, doc_emb))
            q_norm = sum(q * q for q in query_embedding) ** 0.5
            d_norm = sum(d * d for d in doc_emb) ** 0.5

            score = dot_product / (q_norm * d_norm) if q_norm > 0 and d_norm > 0 else 0.0
            scores.append(score)

        # Get top-k indices
        indexed_scores = list(enumerate(scores))
        indexed_scores.sort(key=lambda x: x[1], reverse=True)
        top_k_indices = [i for i, _ in indexed_scores[:k]]

        return [self.documents[i] for i in top_k_indices]


class SimpleRAGSystem:
    """Retrieval-Augmented Generation system."""

    def __init__(self):
        self.client = create_client()
        self.vector_store = SimpleVectorStore()

    def get_embedding(self, text: str) -> List[float]:
        """Get simple word-frequency embedding."""
        vocab = ["python", "programming", "code", "created", "van", "rossum",
                 "syntax", "simple", "readable", "version", "year"]
        words = text.lower().split()

        embedding = [float(sum(1 for word in words if v in word)) for v in vocab]
        norm = sum(e * e for e in embedding) ** 0.5
        return [e / norm for e in embedding] if norm > 0 else embedding

    def index_documents(self, documents: List[str]):
        """Index documents into vector store."""
        print(f"\n[RAG]: Indexing {len(documents)} documents...")
        embeddings = [self.get_embedding(doc) for doc in documents]
        self.vector_store.add_documents(documents, embeddings)
        print("[RAG]: Indexing complete!")

    def retrieve(self, query: str, k: int = 3) -> List[str]:
        """Retrieve relevant documents."""
        print(f"\n[RAG]: Retrieving top {k} documents...")
        query_embedding = self.get_embedding(query)
        docs = self.vector_store.similarity_search(query_embedding, k)
        print(f"[RAG]: Retrieved {len(docs)} documents")
        return docs

    def generate(self, query: str, context_docs: List[str]) -> str:
        """Generate answer using retrieved context."""
        context = "\n\n".join([f"Document {i+1}:\n{doc}"
                               for i, doc in enumerate(context_docs)])

        prompt = f"""Answer the question using ONLY information from the provided documents.

Documents:
{context}

Question: {query}

Answer:"""

        return self.client.complete(prompt=prompt, temperature=0.3, max_tokens=512).strip()

    def query(self, question: str) -> Dict[str, any]:
        """End-to-end RAG query."""
        retrieved_docs = self.retrieve(question, k=3)
        answer = self.generate(question, retrieved_docs)
        return {"question": question, "answer": answer, "sources": retrieved_docs}


# Example usage
if __name__ == "__main__":
    rag = SimpleRAGSystem()

    knowledge_base = [
        "Python was created by Guido van Rossum and first released in 1991.",
        "Python is known for its simple and readable syntax.",
        "Python supports multiple programming paradigms including OOP.",
    ]

    rag.index_documents(knowledge_base)
    result = rag.query("Who created Python and when?")
    print("\nAnswer:", result["answer"])
```

---

## LangChain Implementation

```python
# Simplified for illustration
# Full implementation: code/examples/14-vector-store-rag/basic_vector_store_rag.py

from langchain_community.vectorstores import Chroma
from langchain_anthropic import ChatAnthropic
from langchain.chains import RetrievalQA
from langchain_community.embeddings import HuggingFaceEmbeddings
embeddings = HuggingFaceEmbeddings()
llm = ChatAnthropic(model="claude-sonnet-4-5")
documents = [...]  # List of documents
vectorstore = Chroma.from_texts(documents, embeddings)
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    return_source_documents=True
```

---

## Advanced: Re-ranking

```python
# Simplified for illustration
# Full implementation: code/examples/14-vector-store-rag/basic_vector_store_rag.py

class ReRankingRAG(RAGSystem):
    def retrieve_and_rerank(self, query: str, k: int = 10, top_k: int = 3) -> List[str]:
        candidates = self.retrieve(query, k=k)
        docs_text = "\n\n".join([
            for i, doc in enumerate(candidates)
        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=50,
            messages=[{"role": "user", "content": prompt}]
        rankings = response.content[0].text.strip()
        # ... (parse and return top documents)
        return candidates[:top_k]  # Placeholder
```

---

## Implementation Variations

RAG systems can be implemented in many different ways, each optimized for specific use cases and performance requirements. Understanding these variations helps you design systems that balance accuracy, speed, and cost.

### Dense vs Sparse vs Hybrid Embeddings

The choice of embedding strategy fundamentally affects RAG retrieval quality. Dense embeddings—vectors from models like BERT, BGE, or OpenAI's text-embedding models—excel at capturing semantic relationships. They retrieve documents that share meaning even when using different terminology. If a user asks "How do I fix authentication issues?" dense embeddings will successfully retrieve a document titled "Troubleshooting login problems," recognizing the semantic equivalence despite different wording.

However, dense embeddings struggle with specialized terminology and exact keyword matching. When a user searches for a specific API method name like "create_checkout_session," dense embeddings might retrieve documents about general session management instead of the specific Stripe API method.

Sparse embeddings—typically BM25 (Best Match 25) or TF-IDF—prioritize exact keyword matches. They excel when specific terms matter: product codes, API names, error codes, technical jargon. Sparse vectors contain mostly zeros with only a few non-zero values at positions corresponding to important terms. This sparsity makes them computationally efficient for keyword-focused search.

Hybrid search combines both approaches, using a weighted fusion: `hybrid_score = (1 - alpha) * sparse_score + alpha * dense_score`. The alpha parameter (typically 0.5-0.7) controls the balance between semantic and keyword matching. Production systems tune this based on their use case—technical documentation might use alpha=0.3 (favoring keywords), while customer support FAQs might use alpha=0.7 (favoring semantics).

Recent research validates this approach. Systems using BGE M3 embeddings with hybrid search well surpass pure BM25 or pure dense search in information retrieval benchmarks. More advanced implementations use tri-modal search—combining dense, sparse, and full-text search—with LLM-based re-ranking, achieving 40% improvement in retrieval accuracy over baseline approaches.

Choose dense-only embeddings for general knowledge bases where semantic understanding matters most. Choose sparse-only embeddings for highly technical content with specialized terminology. Choose hybrid search for production systems where users might query either semantically or with specific keywords—this covers the widest range of query types.

### Naive Retrieval vs Re-ranking

The simplest RAG implementation retrieves top-k documents from the vector store and directly feeds them to the LLM. This works surprisingly well for many use cases and minimizes latency. However, retrieval algorithms optimize for ranking—returning documents sorted by relevance score—not for the specific task of providing context to an LLM.

Re-ranking addresses this by retrieving more candidates (e.g., k=10) and then using a more sophisticated model to re-rank them down to the final set (e.g., top-3). The re-ranker might be a cross-encoder model that computes relevance scores between the query and each candidate, or an LLM that explicitly judges which documents are most relevant.

Cross-encoder re-rankers like ColBERT process the query and document together, capturing fine-grained interactions between them. This is more accurate than bi-encoder models (which encode query and document separately) but slower, making cross-encoders impractical for initial retrieval over millions of documents. The two-stage approach—fast bi-encoder retrieval followed by precise cross-encoder re-ranking—offers the best of both worlds.

LLM-based re-ranking uses the generation model itself to rank candidates. You provide the LLM with the query and all candidate documents, asking it to rank them by relevance. This leverages the LLM's reasoning capabilities but adds significant latency and cost—essentially doubling your LLM calls.

For production systems, start with naive retrieval. If retrieval quality proves insufficient, add cross-encoder re-ranking. Reserve LLM-based re-ranking for high-value queries where accuracy justifies the cost. Monitor which queries produce poor results and optimize your re-ranking strategy based on actual user needs.

### Chunking Strategies

Documents rarely fit perfectly into LLM context windows or retrieval chunks. How you split documents into chunks dramatically affects retrieval quality. The most common approach uses fixed-size chunks with overlap—e.g., 500-token chunks with 50-token overlap. This ensures boundary information isn't lost when concepts span chunk boundaries.

However, fixed-size chunking breaks semantic boundaries. A chunk might end mid-sentence or mid-paragraph, losing context. Semantic chunking addresses this by splitting at natural boundaries—paragraphs, sections, or semantic topic shifts. Models like sentence-transformers can identify topic boundaries by detecting when embedding similarity drops between consecutive sentences.

Hierarchical chunking creates multiple granularities: document-level embeddings for coarse retrieval, section-level for medium granularity, and paragraph-level for fine-grained retrieval. This mirrors how humans skim documents—first identifying relevant sections, then diving into specific paragraphs.

Another approach is query-aware chunking: rather than pre-chunking documents, the system extracts relevant excerpts in response to the specific query. This requires processing the full document at query time, limiting it to smaller document collections, but produces perfectly tailored context.

In practice, start with fixed-size chunks (400-800 tokens) with 10-20% overlap. This works well for most content. For highly structured documents (APIs, legal contracts, technical manuals), use structure-aware chunking that respects document hierarchy. For narrative content (articles, books, reports), consider semantic chunking to preserve coherence.

### Single-Stage vs Multi-Stage Retrieval

The simplest RAG pipeline performs a single retrieval: embed the query, search the vector store, return top-k documents. This works well when your knowledge base is focused and homogeneous.

Multi-stage retrieval adds sophistication for complex knowledge bases. The first stage might use binary embeddings or compressed vectors to quickly filter millions of documents down to thousands—achieving 10x faster retrieval with minimal accuracy loss. The second stage uses full-precision embeddings to refine this candidate set. A third stage might apply re-ranking.

Another multi-stage pattern is hierarchical retrieval: first retrieve relevant documents, then retrieve relevant chunks within those documents. This is particularly effective for long documents where the relevant information might be buried in one section.

Recursive retrieval follows references: if a retrieved document mentions another document, the system retrieves and includes that as well. This works well for interconnected knowledge bases like wikis or codebases where concepts reference each other.

The trade-off is latency versus accuracy. Each stage adds processing time—potentially 50-200ms per stage. For interactive applications where sub-second response time matters, stick to single-stage or two-stage retrieval. For high-stakes queries where accuracy justifies latency (legal research, medical diagnosis), multi-stage retrieval with re-ranking provides better results.

---

## Consequences

### Benefits
- **Grounded answers:** Reduces hallucination
- **Up-to-date:** Access to current information
- **Specialized knowledge:** Add domain-specific docs
- **Traceable:** Can cite source documents

### Drawbacks
- **Retrieval quality:** Depends on search accuracy
- **Context limits:** Limited number of docs fit in context
- **Latency:** Additional retrieval step
- **Complexity:** Requires vector store infrastructure

---

## Trade-off Analysis

RAG systems introduce significant complexity and cost compared to simple LLM calls. Understanding the practical implications helps you decide when RAG is worth the investment and how to optimize it for production.

### Performance Implications

RAG approximately doubles the time-to-first-token (TTFT) compared to baseline LLM inference. Measurements from production systems show TTFT increasing from around 495ms to 965ms when adding RAG, with retrieval accounting for approximately 35% of this latency. This breakdown reveals optimization opportunities: faster retrieval reduces overall latency more than marginal LLM optimizations.

For interactive applications—chatbots, customer support, live documentation search—acceptable end-to-end latency typically ranges from 1-3 seconds. Beyond 3 seconds, users disengage. Meeting this target requires keeping retrieval under 500ms-1s and generation under 1-2s. Achieving sub-500ms retrieval demands careful optimization: efficient vector stores (FAISS, HNSW, Qdrant), pre-computed embeddings, and potentially caching frequent queries.

Vector database performance varies significantly by implementation. Benchmark results for 1 million vectors with 1536 dimensions show Qdrant leading with 1,238 queries per second at 3.5ms average latency, followed by Weaviate and Pinecone. For larger datasets (10M+ vectors), performance degrades unless you implement sharding, filtering, or hierarchical retrieval.

Semantic caching represents the largest optimization opportunity. By recognizing when a new query is semantically similar to a previous query, the system can return cached results without retrieval or generation. Production systems report cache hit rates of 30-50% for customer support and documentation queries, effectively cutting costs and latency in half for those queries.

Two-stage retrieval using binary embeddings for coarse filtering achieves 96.45% of full-precision retrieval accuracy at 10x faster speeds. The system first uses 1-bit (binary) embeddings to filter millions of documents to thousands in milliseconds, then applies full-precision embeddings to this smaller set. This approach scales to massive document collections while maintaining interactive latency.

### Cost Considerations

RAG systems introduce costs across multiple dimensions: embedding generation, vector storage, retrieval compute, and increased LLM token usage.

Embedding costs accumulate quickly in production. Generating embeddings for documents requires API calls to embedding providers (OpenAI, Cohere, Google) or compute resources for self-hosted models. A typical pricing structure charges $0.0001 per 1,000 tokens for embeddings. Indexing 1 million documents averaging 500 tokens each costs $50 using commercial APIs. For systems that frequently update documents or process user uploads, embedding costs can reach thousands of dollars monthly.

Self-hosted embedding models dramatically reduce these costs. Running BERT-based or sentence-transformers models on your infrastructure eliminates per-token charges. The trade-off is infrastructure management—provisioning GPUs, handling scaling, monitoring uptime. The crossover point where self-hosting becomes economical is typically around 10 billion tokens monthly or when managed service costs exceed $10,000/month.

Vector storage costs depend on scale and provider. Managed vector databases (Pinecone, Weaviate Cloud) typically charge based on vector dimensions and count. Storing 1 million 1536-dimensional vectors might cost $70-100/month. Self-hosted solutions (Qdrant, Milvus on your infrastructure) reduce this to pure compute and storage costs—potentially $20-30/month for equivalent capacity.

However, the largest cost is often increased LLM token usage. RAG adds retrieved documents to every prompt, increasing token consumption by 500-2000 tokens per query depending on how many documents you retrieve and how long they are. Over millions of queries, this dominates total cost. A system processing 1 million queries monthly with 1,000 additional tokens per query consumes 1 billion tokens, costing $3,000-15,000 depending on the model (GPT-4 vs Claude vs open-source).

Cost optimization strategies include: aggressive chunk size tuning (smaller chunks reduce tokens while maintaining relevance), prompt compression (summarize retrieved documents before feeding to the LLM), caching (avoid redundant retrieval and generation), and using cheaper models for retrieval-based queries (retrieved context reduces the need for the most capable models).

Production teams report 10x cost reductions through systematic optimization—moving from $10,000/month to $1,000/month by combining semantic caching, self-hosted embeddings, and prompt optimization. Azure AI Search users report 92.5% cost reductions (from $1,000/month to $75/month) using advanced compression techniques. The key is measuring where costs concentrate and optimizing those specific bottlenecks.

### Maintenance Burden

RAG systems introduce operational complexity beyond standard LLM applications. You now maintain a vector database in addition to your application servers and LLM APIs. This database requires monitoring, backup, updates, and scaling.

Vector store infrastructure failures manifest in subtle ways. Unlike a traditional database where downtime means clear errors, a degraded vector store might return poor retrieval results, leading to incorrect but plausible LLM answers. Production systems need monitoring for retrieval quality—tracking metrics like mean reciprocal rank (MRR) or normalized discounted cumulative gain (NDCG) to detect degradation.

Document update cycles add complexity. When source documents change, you must regenerate embeddings and update the vector store. A simple approach recreates embeddings for all updated documents, but this can be slow for large document sets. Incremental updates require tracking which documents changed and selectively updating their embeddings. Some systems maintain versioned embeddings, allowing graceful rollback if updates degrade retrieval quality.

Debugging RAG systems is challenging because failures span multiple components. An incorrect answer might result from poor retrieval (wrong documents), poor chunking (relevant information split across chunks), poor ranking (correct document ranked too low), or poor generation (LLM misinterprets retrieved context). Effective debugging requires logging the full pipeline—query embedding, retrieved documents with scores, the final prompt sent to the LLM, and the generated response.

Data quality determines RAG effectiveness. Poorly written documents, documents with unclear structure, or documents containing conflicting information all degrade retrieval and generation quality. Unlike traditional search where users can scan results and judge quality themselves, RAG embeds this quality issue into generated responses. Production systems need content quality processes—reviewing and curating source documents, identifying and resolving conflicts, and maintaining documentation standards.

### When NOT to Use This Pattern

RAG solves specific problems—lack of up-to-date information, domain-specific knowledge, and hallucination reduction—but introduces complexity and cost. Not every LLM application benefits from RAG.

Avoid RAG when the LLM's training data already contains the necessary knowledge. General question answering, creative writing, and common programming tasks don't benefit from retrieval. Adding RAG to these use cases increases cost and latency without improving quality.

Skip RAG when your knowledge base is small enough to fit entirely in the LLM's context window. If you have 50 pages of company policies, simply including them in the system prompt is simpler than implementing RAG. The cutoff depends on the model's context window—with models supporting 128K or 200K tokens, you can include substantial knowledge directly.

Avoid RAG when retrieval accuracy is fundamentally limited by your content. If your documents don't contain answers to expected queries, RAG will retrieve irrelevant documents, and the LLM will either hallucinate or correctly state that it doesn't know. In this case, the problem is content gaps, not architecture. Fix the content first.

Consider whether fine-tuning better addresses your needs. If you need the model to internalize a specific writing style, terminology, or reasoning approach, fine-tuning teaches the model directly rather than relying on retrieval. RAG excels at factual grounding, while fine-tuning excels at behavioral adaptation. Sometimes you need both—fine-tune for style and reasoning, RAG for facts.

Finally, evaluate the cost-benefit carefully. If improving answer accuracy from 85% to 95% requires $5,000/month in RAG infrastructure and engineering time, but user satisfaction doesn't materially increase, the investment isn't justified. Start with simple prompting, measure performance, and add RAG only when you've identified specific retrieval-solvable failure modes.

---

## Known Uses

RAG has become a foundational pattern in production LLM applications across industries. These real-world implementations demonstrate both the versatility and the practical considerations of RAG systems.

### DoorDash Delivery Support

DoorDash implemented RAG for their "Dasher" (delivery driver) support system, combining three key components: the RAG retrieval system, LLM guardrails, and an LLM judge for quality control. When a Dasher reports a problem, the system first condenses the conversation to extract the core issue accurately. It then searches the knowledge base for the most relevant support articles and retrieves past resolved cases with similar problems. The retrieved information—both knowledge base articles and historical solutions—feeds into an LLM to craft contextually appropriate responses. This multi-source RAG approach (combining documentation with historical cases) provides both authoritative information and proven solutions.

### Shopify Sidekick

Shopify's Sidekick chatbot uses RAG to deliver precise, merchant-specific answers. When a merchant asks about products, account issues, or troubleshooting, Sidekick retrieves relevant data from store inventories, order histories, FAQs, and Shopify's documentation. This implementation demonstrates personalized RAG—the system retrieves from both global knowledge (Shopify docs) and merchant-specific data (their store's configuration and history). The retrieval blends public and private knowledge to provide answers that are both accurate and specific to that merchant's setup.

### Enterprise Customer Support Platforms

Several enterprise platforms have deployed production RAG systems for customer support. Google Cloud's Contact Center AI integrates RAG to offer personalized, real-time solutions, pulling from product documentation, past support tickets, and customer-specific configuration data. This reduces the need for human agent escalation and provides consistent, accurate answers.

A retail startup case study (using AWS and LlamaIndex) demonstrates the practical engineering of production RAG. They transformed an overwhelmed support system into an efficient AI-powered solution delivering consistent sub-500ms response times while maintaining high accuracy. Their architecture uses AWS SageMaker for model hosting, S3 for document storage, and OpenSearch for vector search, with LlamaIndex orchestrating the RAG pipeline.

### Salesforce Agentforce

Salesforce's Agentforce platform uses Agentic RAG (RAG combined with agent capabilities) for customer service automation. Fisher & Paykel's deployment handles 66% of external customer queries and 84% of internal employee questions using this system. The RAG component pulls relevant context from product manuals, CRM data, warranty policies, and troubleshooting guides. The agentic component adds the ability to take actions—creating support tickets, updating records, escalating to humans—based on retrieved information.

### Open-Source RAG Platforms

Several open-source projects demonstrate production-ready RAG implementations. **RAGFlow**, with over 20,000 GitHub stars, is a leading open-source RAG engine that fuses RAG with agent capabilities. It provides a complete platform for transforming complex data into production-ready AI systems with high precision and efficiency.

**Verba (The Golden RAGtriever)** by Weaviate offers an end-to-end, user-friendly RAG interface out of the box. It combines state-of-the-art RAG techniques with Weaviate's vector database and allows choosing between different RAG frameworks, data types, chunking techniques, and LLM providers based on specific use cases. This modularity makes it valuable for prototyping and production deployments.

**FlashRAG** provides an efficient, modular toolkit for researchers and developers to reproduce existing RAG methods and develop custom algorithms. It includes 12 state-of-the-art RAG implementations and 32 benchmark datasets, making it valuable for comparing approaches and optimizing RAG pipelines.

### Documentation and Knowledge Management

Many organizations deploy RAG for internal knowledge management. Developer documentation platforms use RAG to answer questions about APIs, SDKs, and best practices. Rather than users manually searching documentation, they ask natural language questions and receive answers grounded in official docs with citations to source material.

LangChain and LlamaIndex themselves use RAG for their documentation chat interfaces. Users ask questions about how to use these frameworks, and RAG retrieves relevant documentation sections to generate accurate, cited answers. This self-referential use case demonstrates RAG's effectiveness for technical documentation.

### Legal and Compliance Research

Legal research platforms increasingly use RAG to retrieve relevant case law, statutes, and precedents. A query about contract law might retrieve relevant cases, synthesize their holdings, and present a summary with citations. The ability to trace answers back to source documents is crucial in legal contexts where provenance matters.

Compliance systems use RAG to answer questions about regulatory requirements, pulling from constantly updated regulatory documents. When regulations change, updating the document store automatically updates the system's knowledge without retraining models.

### Medical and Healthcare Applications

Healthcare organizations use RAG to retrieve medical literature, treatment protocols, and drug interaction information. A physician query about treatment options for a specific condition retrieves relevant clinical studies and guidelines. The grounding in authoritative sources reduces hallucination risk—critical in medical contexts where incorrect information has serious consequences.

However, medical RAG systems face unique challenges: medical literature contains conflicting studies, protocols vary by institution, and liability concerns require extreme accuracy. Production medical RAG systems typically include human review and strong disclaimers.

### Enterprise Search and Productivity

Companies deploy RAG for internal search across documents, emails, Slack messages, and codebases. Rather than keyword search returning hundreds of documents for users to review, RAG synthesizes answers from the most relevant sources. This transforms search from document retrieval to question answering.

Productivity tools like Notion AI and Mem.ai use RAG to answer questions about your notes and documents. These systems face interesting challenges around personalization (each user has different documents), privacy (users' content must remain isolated), and scale (supporting millions of users with individual document stores).

---

## Related Patterns

RAG rarely exists in isolation. Understanding how it composes with other agent patterns helps you build more sophisticated systems.

### RAG and Memory Patterns

RAG can be understood as a form of semantic long-term memory. While Memory Patterns typically focus on conversation history and user preferences, RAG focuses on domain knowledge. However, the underlying mechanism—vector retrieval—is identical.

This suggests a unified architecture: maintain multiple vector stores—one for conversation history, one for domain knowledge, one for past successful solutions. The retrieval layer queries whichever stores are relevant to the current query. A customer support agent might simultaneously retrieve: (1) this customer's past conversations, (2) relevant documentation, and (3) how similar issues were resolved for other customers. All three use vector retrieval, but the content and update patterns differ.

Some systems blur the boundary further by storing conversation summaries in the same vector store as documents. This allows semantic retrieval across both conversations and documentation, with the relevance score determining which surfaces.

### RAG and Skills (Tool Use)

RAG can be implemented as a skill that agents invoke when they need external knowledge. The agent recognizes when a query requires specialized information and calls a RAG tool, which performs retrieval and returns relevant documents. This tool-based approach makes RAG optional rather than mandatory—simple queries skip retrieval, complex queries invoke it.

This pattern is particularly effective in multi-capability agents. A coding assistant might have skills for running code, searching documentation (RAG), and editing files. When the user asks "How does the authentication API work?", the agent invokes the documentation RAG skill. When they ask "Run the tests," it invokes the code execution skill instead.

Implementing RAG as a skill also enables using multiple specialized RAG systems. One skill searches API documentation, another searches troubleshooting guides, another searches code examples. The agent chooses which RAG skill to invoke based on query classification.

### RAG and Routing

Routing patterns—directing queries to specialized sub-agents—often combine with RAG. A router might direct technical questions to a RAG-enabled technical agent, billing questions to a billing agent with RAG over financial documents, and general chat to a conversational agent without RAG.

Alternatively, routing can happen within RAG: different query types retrieve from different document collections. A hybrid approach uses query classification to determine which vector stores to search, potentially improving retrieval quality by narrowing the search space.

### RAG and Reflexion

Reflexion—where agents reflect on failures and improve—can use RAG to retrieve relevant past failures and their resolutions. When an agent encounters an error, it retrieves similar past errors, reviews how they were resolved, and applies those lessons.

This creates a learning loop: errors and their solutions get stored in a vector store, future errors trigger retrieval of similar cases, and the agent learns from past experience. This is episodic learning through RAG—using retrieval as a mechanism for experience-based improvement.

### Evolution Path: Simple to Complex

RAG implementations follow a natural progression from simple to sophisticated, allowing you to start minimal and add complexity as needed.

**Level 1: Direct Prompting**—Include all necessary knowledge directly in the prompt. Works when the knowledge base is small (< 10KB) and rarely changes. Simple but limited.

**Level 2: Naive RAG**—Embed query, retrieve top-k documents, generate answer. This basic RAG handles most use cases and is straightforward to implement using existing tools (LangChain, LlamaIndex).

**Level 3: RAG with Re-ranking**—Retrieve more candidates (k=10), re-rank using cross-encoder, use top-3 for generation. Improves retrieval quality at the cost of added latency and complexity.

**Level 4: Hybrid Search RAG**—Combine dense and sparse retrieval for better coverage of semantic and keyword queries. Requires more sophisticated vector stores but significantly improves retrieval accuracy across diverse query types.

**Level 5: Multi-Source RAG**—Retrieve from multiple document collections (docs, code, chat history, tickets). Merge and re-rank results across sources. Handles complex enterprise knowledge bases spanning multiple systems.

**Level 6: Agentic RAG**—RAG becomes one tool among many. The agent decides when to retrieve, from which sources, and how to combine retrieved information with other capabilities (code execution, API calls, database queries). This creates flexible, adaptive systems.

**Level 7: Self-Improving RAG**—System monitors retrieval quality, identifies failures, updates document indices, tunes retrieval parameters, and potentially rewrites documents for better retrievability. This requires substantial infrastructure but can achieve continuous improvement.

Most production systems operate at Levels 2-4. Levels 5-7 are justified for high-complexity enterprise applications or research systems exploring the boundaries of RAG capabilities.

### Alternative Patterns

When you identify a need for "external knowledge," RAG is the default solution, but alternatives might better fit certain scenarios.

**Fine-tuning** internalizes knowledge into the model's weights rather than retrieving it. This works well for knowledge that's relatively stable (doesn't change frequently), moderate in size (too large for prompts, not so large fine-tuning becomes prohibitive), and deeply integrated with reasoning (the model needs to reason with this knowledge, not just cite it). Fine-tuning trades flexibility (updating knowledge requires retraining) for speed (no retrieval latency).

**Prompt Engineering with Examples** can sometimes substitute for RAG. Instead of retrieving relevant documents, provide carefully curated examples in the prompt. This works when the knowledge can be conveyed through a few high-quality examples rather than comprehensive documentation.

**API/Tool Use** might be better than RAG when knowledge is structured and queryable. Instead of retrieving documents about customer accounts, call an API that returns current account status. Instead of retrieving product inventory documents, query the inventory database directly. RAG works best for unstructured knowledge (text documents), while APIs work best for structured data.

**Long Context Models** with 128K-200K token context windows can sometimes eliminate the need for RAG. If your entire knowledge base fits in the context window, include it directly. This trades token costs (paying for large contexts repeatedly) for simplicity (no retrieval infrastructure). The crossover point depends on query volume and knowledge base size.

Choose the pattern that most directly addresses your specific knowledge access needs. RAG excels when you need flexible, updatable access to large unstructured knowledge bases. For other scenarios, alternative patterns might be simpler and more effective.

---

## Related Patterns

- **Memory Patterns:** RAG is semantic long-term memory
- **Skills Pattern:** RAG can be a skill
- **Routing:** Route to RAG for knowledge-intensive queries

---

## References

1. Lewis et al. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS, 2020.
2. LangChain. *RAG.* https://python.langchain.com/docs/use_cases/question_answering/
3. Anthropic. *Prompt Engineering for RAG.* https://docs.anthropic.com/claude/docs/

---

*Pattern documented: 2025-10-19*
