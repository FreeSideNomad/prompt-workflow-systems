# Vector Store RAG Pattern

## Overview

Vector Store RAG (Retrieval-Augmented Generation) enhances
LLM responses with relevant external knowledge by retrieving
contextually similar documents from a vector database,
combining retrieval and generation for accurate, grounded
answers.

## Examples

### basic_vector_store_rag.py
Simple RAG system with in-memory vector store:
- Document indexing with embeddings
- Semantic similarity search
- Context-aware answer generation
- Source citation

```bash
python basic_vector_store_rag.py
```

**Expected behavior:**
- Indexes knowledge base documents
- Retrieves relevant documents for queries
- Generates answers grounded in retrieved context
- Avoids hallucination by using only provided docs

## Key Concepts

1. **Vector Store**: Stores document embeddings for
   similarity search
2. **Retrieval**: Finds relevant documents using
   semantic similarity
3. **Augmentation**: Adds retrieved docs to LLM prompt
4. **Generation**: Creates grounded answers with sources

## When to Use

- ✅ Q&A over documentation or knowledge bases
- ✅ Customer support with FAQ databases
- ✅ Research tasks requiring source citations
- ✅ Domain-specific applications needing accuracy
- ✅ When LLM knowledge cutoff is a limitation
- ✅ To reduce hallucination on factual tasks

## When NOT to Use

- ❌ Creative writing (retrieval may constrain)
- ❌ General conversation (no knowledge needed)
- ❌ When documents don't contain relevant info
- ❌ Real-time data (indexing lag)

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
14-vector-store-rag.md`
