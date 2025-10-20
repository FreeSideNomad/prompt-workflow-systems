#!/usr/bin/env python3
"""
Basic Vector Store RAG example.

Demonstrates retrieval-augmented generation using a simple
in-memory vector store with cosine similarity search.
"""

import sys
import os
from typing import List, Dict
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../..", ".env")
)

from common import create_client


class SimpleVectorStore:
    """In-memory vector store using simple embeddings."""

    def __init__(self):
        self.documents: List[str] = []
        self.embeddings: List[List[float]] = []

    def add_documents(
        self,
        docs: List[str],
        embeddings: List[List[float]]
    ):
        """Add documents with their embeddings."""
        self.documents.extend(docs)
        self.embeddings.extend(embeddings)

    def similarity_search(
        self,
        query_embedding: List[float],
        k: int = 3
    ) -> List[str]:
        """Find k most similar documents using cosine."""
        if not self.embeddings:
            return []

        # Calculate cosine similarity scores
        scores = []
        for doc_emb in self.embeddings:
            # Cosine similarity
            dot_product = sum(
                q * d for q, d in
                zip(query_embedding, doc_emb)
            )
            q_norm = sum(q * q for q in query_embedding) ** 0.5
            d_norm = sum(d * d for d in doc_emb) ** 0.5

            if q_norm > 0 and d_norm > 0:
                score = dot_product / (q_norm * d_norm)
            else:
                score = 0.0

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
        """
        Get simple embedding for text.

        Note: This uses a simple word-based approach.
        In production, use proper embedding models like
        OpenAI embeddings, sentence-transformers, etc.
        """
        # Simple word frequency-based embedding
        # Create a vocabulary from common words
        vocab = [
            "python", "programming", "language", "code",
            "created", "designed", "developed", "van",
            "rossum", "guido", "syntax", "simple",
            "readable", "paradigm", "foundation",
            "released", "version", "year", "1991",
            "2008", "open", "source", "community",
            "web", "data", "science", "learning",
            "machine", "framework", "library",
        ]

        # Convert text to lowercase words
        words = text.lower().split()

        # Create embedding vector
        embedding = []
        for vocab_word in vocab:
            # Count occurrences
            count = sum(
                1 for word in words
                if vocab_word in word
            )
            embedding.append(float(count))

        # Normalize
        norm = sum(e * e for e in embedding) ** 0.5
        if norm > 0:
            embedding = [e / norm for e in embedding]

        return embedding

    def index_documents(self, documents: List[str]):
        """Index documents into vector store."""
        print(f"\n[RAG]: Indexing {len(documents)} "
              f"documents...")

        embeddings = [
            self.get_embedding(doc) for doc in documents
        ]
        self.vector_store.add_documents(
            documents,
            embeddings
        )

        print(f"[RAG]: Indexing complete!")

    def retrieve(
        self,
        query: str,
        k: int = 3
    ) -> List[str]:
        """Retrieve relevant documents."""
        print(f"\n[RAG]: Retrieving top {k} documents "
              f"for query...")

        query_embedding = self.get_embedding(query)
        docs = self.vector_store.similarity_search(
            query_embedding,
            k
        )

        print(f"[RAG]: Retrieved {len(docs)} documents")
        return docs

    def generate(
        self,
        query: str,
        context_docs: List[str]
    ) -> str:
        """Generate answer using retrieved context."""
        print(f"[RAG]: Generating answer...")

        context = "\n\n".join([
            f"Document {i+1}:\n{doc}"
            for i, doc in enumerate(context_docs)
        ])

        prompt = f"""Answer the question using ONLY
information from the provided documents. If the answer
is not in the documents, say so clearly.

Documents:
{context}

Question: {query}

Answer:"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=512
        )

        return response.strip()

    def query(self, question: str) -> Dict[str, any]:
        """End-to-end RAG query."""
        print("\n" + "=" * 70)
        print(f"QUERY: {question}")
        print("=" * 70)

        # Retrieve relevant documents
        retrieved_docs = self.retrieve(question, k=3)

        # Generate answer
        answer = self.generate(question, retrieved_docs)

        return {
            "question": question,
            "answer": answer,
            "sources": retrieved_docs
        }


def main():
    """Run RAG examples."""

    print("=" * 70)
    print("Vector Store RAG Pattern Demo")
    print("=" * 70)

    # Initialize RAG system
    rag = SimpleRAGSystem()

    # Knowledge base about Python
    knowledge_base = [
        "Python was created by Guido van Rossum and "
        "first released in 1991. It emphasized code "
        "readability and simplicity.",

        "Python is known for its simple and readable "
        "syntax, which makes it an excellent language "
        "for beginners and experts alike.",

        "Python supports multiple programming paradigms "
        "including procedural, object-oriented, and "
        "functional programming.",

        "The Python Software Foundation is a non-profit "
        "organization that manages and promotes the "
        "development of Python.",

        "Python 3.0 was released in December 2008 with "
        "breaking changes from Python 2. Python 2 "
        "reached end of life in 2020.",

        "Python is widely used in web development, data "
        "science, machine learning, automation, and "
        "scientific computing.",

        "Popular Python frameworks include Django and "
        "Flask for web development, and NumPy and "
        "Pandas for data science.",
    ]

    # Index documents
    rag.index_documents(knowledge_base)

    # Query 1: Factual question
    result1 = rag.query("Who created Python and when?")

    print("\n" + "-" * 70)
    print("ANSWER:")
    print("-" * 70)
    print(result1["answer"])

    print("\n" + "-" * 70)
    print("SOURCES:")
    print("-" * 70)
    for i, source in enumerate(result1["sources"], 1):
        print(f"{i}. {source[:60]}...")

    # Query 2: Different topic
    result2 = rag.query(
        "What programming paradigms does Python support?"
    )

    print("\n" + "-" * 70)
    print("ANSWER:")
    print("-" * 70)
    print(result2["answer"])

    print("\n" + "-" * 70)
    print("SOURCES:")
    print("-" * 70)
    for i, source in enumerate(result2["sources"], 1):
        print(f"{i}. {source[:60]}...")

    # Query 3: Out of scope question
    result3 = rag.query(
        "What is the capital of France?"
    )

    print("\n" + "-" * 70)
    print("ANSWER:")
    print("-" * 70)
    print(result3["answer"])

    print("\n\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print("RAG prevents hallucination by grounding answers")
    print("in retrieved documents. Questions outside the")
    print("knowledge base are correctly identified.")
    print("=" * 70)


if __name__ == "__main__":
    main()
