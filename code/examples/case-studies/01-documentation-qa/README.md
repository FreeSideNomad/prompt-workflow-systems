# Documentation Q&A System

A complete implementation demonstrating how RAG, Memory,
and Routing patterns compose to build a practical
documentation assistant.

## Overview

This case study implements an interactive Q&A system
that answers questions about Python's asyncio library
by intelligently combining three core patterns:

1. **RAG (Retrieval-Augmented Generation)**: Retrieves
   relevant documentation chunks before answering
2. **Memory**: Maintains conversation context for
   multi-turn interactions
3. **Routing**: Directs queries to appropriate
   documentation sections

## Features

- 12 comprehensive asyncio documentation files
- Simple vector search using token-based similarity
- Conversation memory tracking recent Q&A turns
- Smart routing to relevant doc sections
- Interactive chat interface or demo mode
- Complete pattern integration

## Quick Start

### Installation

```bash
# Navigate to this directory
cd code/examples/case-studies/01-documentation-qa

# Dependencies should already be installed
# If not: pip install anthropic openai pydantic
```

### Configuration

Set your API key in `/code/.env`:

```bash
PROMPT_API_KEY=your-openai-api-key-here
PROMPT_API_MODEL=gpt-4.1
```

### Run Interactive Chat

```bash
python doc_qa_system.py
```

### Run Demo

```bash
python doc_qa_system.py --demo
```

## Architecture

```
User Query
    |
    v
[Router] --> Determines relevant doc section
    |
    v
[Vector Store (RAG)] --> Retrieves top-k docs
    |
    v
[Memory] --> Adds conversation context
    |
    v
[LLM] --> Generates answer
    |
    v
Answer + Memory Update
```

## How It Works

### 1. RAG Pattern

Simple token-based vector search:
- Documents tokenized into lowercase words
- Query tokenized the same way
- Similarity = term overlap / query length
- Returns top 3 most relevant documents

### 2. Memory Pattern

Conversation buffer:
- Stores last 5 Q&A turns
- Includes context in prompts
- Enables follow-up questions
- Can be cleared with 'clear' command

### 3. Routing Pattern

Keyword-based routing:
- 11 predefined documentation sections
- Keywords matched against query
- Filters vector search to relevant section
- Falls back to searching all docs

## Code Structure

```
01-documentation-qa/
├── doc_qa_system.py       # Main implementation
├── README.md              # This file
├── GUIDE.md              # Detailed narrative guide
├── test_doc_qa.py        # Tests
└── docs/                 # Documentation corpus
    ├── 01-introduction.md
    ├── 02-coroutines.md
    ├── 03-event-loop.md
    ├── 04-tasks.md
    ├── 05-streams.md
    ├── 06-synchronization.md
    ├── 07-queues.md
    ├── 08-error-handling.md
    ├── 09-testing.md
    ├── 10-common-patterns.md
    ├── 11-performance.md
    └── 12-best-practices.md
```

## Implementation Details

### SimpleVectorStore

Educational implementation using:
- Token-based similarity (not embeddings)
- In-memory document storage
- Linear search (O(n) complexity)

Production alternatives:
- FAISS for vector search
- Sentence transformers for embeddings
- ChromaDB, Pinecone, or Weaviate

### ConversationMemory

Simple buffer memory:
- Fixed window size (5 turns)
- Character-limited context (1000 chars)
- FIFO eviction policy

Production alternatives:
- Summary-based memory
- Entity extraction
- Semantic memory retrieval

### QueryRouter

Keyword matching router:
- Pattern matching on query terms
- Section-specific keyword lists
- Scoring based on keyword overlap

Production alternatives:
- LLM-based classification
- Semantic similarity routing
- Intent detection models

## Testing

Run tests:

```bash
python -m pytest test_doc_qa.py -v
```

Tests cover:
- Document loading
- Vector search
- Memory management
- Query routing
- End-to-end Q&A

## Limitations

This is an educational implementation with:

1. Simple token-based similarity (not embeddings)
2. Linear search (slow for large doc sets)
3. Keyword routing (not semantic)
4. No chunking strategy
5. No answer validation

For production use, consider:
- Proper embeddings (sentence-transformers)
- Vector databases (FAISS, Pinecone)
- Semantic routing with LLMs
- Document chunking strategies
- Answer evaluation and filtering

## Extension Ideas

1. Add embeddings with sentence-transformers
2. Implement semantic search with FAISS
3. Add source citations to answers
4. Implement hybrid search (keyword + semantic)
5. Add answer quality scoring
6. Support multiple documentation sources
7. Add web interface with Streamlit
8. Implement RAG evaluation metrics

## Related Patterns

See also:
- `/examples/14-vector-store-rag/` for RAG details
- `/examples/13-memory-patterns/` for memory variants
- `/examples/12-routing/` for routing approaches

## License

Part of the Prompt-Driven Agent Workflows guide.
Educational use only.
