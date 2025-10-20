#!/usr/bin/env python3
"""
Documentation Q&A System

Demonstrates integration of three key patterns:
- RAG: Retrieve relevant docs via simple vector search
- Memory: Maintain conversation context
- Routing: Direct queries to appropriate doc sections

This is a working example showing how patterns compose
to solve real-world problems.
"""

import sys
import os
import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from collections import Counter

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../../..")
)

from common import create_client


# ============================================================
# PATTERN 1: SIMPLE RAG (Retrieval-Augmented Generation)
# ============================================================

@dataclass
class Document:
    """A documentation chunk with metadata."""
    id: str
    title: str
    content: str
    filepath: str
    section: str
    tokens: List[str] = field(default_factory=list)

    def __post_init__(self):
        if not self.tokens:
            self.tokens = simple_tokenize(self.content)


def simple_tokenize(text: str) -> List[str]:
    """Simple word tokenization (lowercase, alphanumeric)."""
    return re.findall(r'\b\w+\b', text.lower())


def compute_similarity(
    query_tokens: List[str],
    doc_tokens: List[str]
) -> float:
    """Compute similarity using token overlap (TF-IDF-like)."""
    if not query_tokens or not doc_tokens:
        return 0.0

    # Count term frequencies
    query_counts = Counter(query_tokens)
    doc_counts = Counter(doc_tokens)

    # Compute overlap score
    overlap = 0.0
    for term, count in query_counts.items():
        if term in doc_counts:
            # Simple TF scoring
            overlap += min(count, doc_counts[term])

    # Normalize by query length
    return overlap / len(query_tokens)


class SimpleVectorStore:
    """
    Simple vector store using token-based similarity.

    In production, use:
    - Sentence transformers for embeddings
    - FAISS/Pinecone for vector search
    - Proper chunking strategies

    This implementation is educational.
    """

    def __init__(self):
        self.documents: List[Document] = []

    def add_document(self, doc: Document):
        """Add a document to the store."""
        self.documents.append(doc)

    def search(
        self,
        query: str,
        top_k: int = 3,
        section_filter: Optional[str] = None
    ) -> List[Tuple[Document, float]]:
        """
        Search for relevant documents.

        Args:
            query: Search query
            top_k: Number of results to return
            section_filter: Optional section to filter by

        Returns:
            List of (document, score) tuples
        """
        query_tokens = simple_tokenize(query)

        # Filter by section if specified
        docs = self.documents
        if section_filter:
            docs = [
                d for d in docs
                if section_filter.lower() in d.section.lower()
            ]

        # Score all documents
        scored = []
        for doc in docs:
            score = compute_similarity(
                query_tokens,
                doc.tokens
            )
            scored.append((doc, score))

        # Sort by score and return top_k
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


# ============================================================
# PATTERN 2: CONVERSATION MEMORY
# ============================================================

@dataclass
class ConversationTurn:
    """A single Q&A turn in conversation."""
    question: str
    answer: str
    context_used: List[str]


class ConversationMemory:
    """
    Maintains conversation history for context.

    Implements a simple buffer memory with:
    - Recent turn tracking
    - Context window management
    - Conversation summarization
    """

    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.turns: List[ConversationTurn] = []

    def add_turn(
        self,
        question: str,
        answer: str,
        context_used: List[str]
    ):
        """Add a conversation turn."""
        turn = ConversationTurn(
            question=question,
            answer=answer,
            context_used=context_used
        )
        self.turns.append(turn)

        # Keep only recent turns
        if len(self.turns) > self.max_turns:
            self.turns = self.turns[-self.max_turns:]

    def get_context(self, max_chars: int = 1000) -> str:
        """
        Get conversation context for LLM prompt.

        Args:
            max_chars: Maximum characters to include

        Returns:
            Formatted conversation history
        """
        if not self.turns:
            return ""

        context_parts = ["Previous conversation:\n"]
        current_length = len(context_parts[0])

        # Add turns from most recent backwards
        for turn in reversed(self.turns):
            turn_text = (
                f"Q: {turn.question}\n"
                f"A: {turn.answer}\n\n"
            )

            if current_length + len(turn_text) > max_chars:
                break

            context_parts.insert(1, turn_text)
            current_length += len(turn_text)

        return "".join(context_parts)

    def clear(self):
        """Clear all conversation history."""
        self.turns = []


# ============================================================
# PATTERN 3: QUERY ROUTING
# ============================================================

@dataclass
class Route:
    """A routing destination."""
    name: str
    keywords: List[str]
    description: str


class QueryRouter:
    """
    Routes queries to appropriate documentation sections.

    Uses keyword matching and LLM classification to
    determine which section of docs is most relevant.
    """

    def __init__(self, client):
        self.client = client
        self.routes = self._define_routes()

    def _define_routes(self) -> List[Route]:
        """Define available routes (doc sections)."""
        return [
            Route(
                name="introduction",
                keywords=[
                    "what is",
                    "overview",
                    "introduction",
                    "getting started",
                    "basics",
                    "beginner"
                ],
                description="General intro and concepts"
            ),
            Route(
                name="coroutines",
                keywords=[
                    "coroutine",
                    "async def",
                    "await",
                    "async function"
                ],
                description="Coroutines and async/await"
            ),
            Route(
                name="event loop",
                keywords=[
                    "event loop",
                    "run",
                    "asyncio.run",
                    "loop"
                ],
                description="Event loop mechanics"
            ),
            Route(
                name="tasks",
                keywords=[
                    "task",
                    "create_task",
                    "gather",
                    "concurrent",
                    "parallel"
                ],
                description="Task management and concurrency"
            ),
            Route(
                name="streams",
                keywords=[
                    "stream",
                    "tcp",
                    "server",
                    "network",
                    "socket"
                ],
                description="Network streams and I/O"
            ),
            Route(
                name="synchronization",
                keywords=[
                    "lock",
                    "event",
                    "semaphore",
                    "condition",
                    "sync"
                ],
                description="Synchronization primitives"
            ),
            Route(
                name="queues",
                keywords=[
                    "queue",
                    "producer",
                    "consumer",
                    "fifo"
                ],
                description="Queue-based communication"
            ),
            Route(
                name="error handling",
                keywords=[
                    "error",
                    "exception",
                    "try",
                    "catch",
                    "timeout",
                    "cancel"
                ],
                description="Error and exception handling"
            ),
            Route(
                name="testing",
                keywords=[
                    "test",
                    "pytest",
                    "mock",
                    "unittest"
                ],
                description="Testing async code"
            ),
            Route(
                name="patterns",
                keywords=[
                    "pattern",
                    "example",
                    "best practice"
                ],
                description="Common patterns and idioms"
            ),
            Route(
                name="performance",
                keywords=[
                    "performance",
                    "optimize",
                    "speed",
                    "slow",
                    "fast"
                ],
                description="Performance optimization"
            ),
        ]

    def route(self, query: str) -> Optional[str]:
        """
        Determine which section to search.

        Args:
            query: User's question

        Returns:
            Section name or None for general search
        """
        query_lower = query.lower()

        # Score each route
        scores = []
        for route in self.routes:
            score = sum(
                1 for keyword in route.keywords
                if keyword in query_lower
            )
            scores.append((route.name, score))

        # Get best match
        scores.sort(key=lambda x: x[1], reverse=True)

        if scores[0][1] > 0:
            return scores[0][0]

        return None  # No specific route, search all


# ============================================================
# MAIN Q&A SYSTEM
# ============================================================

class DocumentationQASystem:
    """
    Complete Q&A system combining RAG, Memory, and Routing.

    Architecture:
        Query → Router → Vector Store → LLM → Answer
                  ↓                        ↑
              Memory ←────────────────────┘
    """

    def __init__(self, docs_dir: str):
        self.client = create_client()
        self.vector_store = SimpleVectorStore()
        self.memory = ConversationMemory(max_turns=5)
        self.router = QueryRouter(self.client)

        # Load documentation
        self._load_docs(docs_dir)

    def _load_docs(self, docs_dir: str):
        """Load all documentation files into vector store."""
        docs_path = Path(docs_dir)

        if not docs_path.exists():
            raise ValueError(f"Docs directory not found: "
                           f"{docs_dir}")

        for md_file in sorted(docs_path.glob("*.md")):
            content = md_file.read_text()

            # Extract title from first heading
            title_match = re.search(
                r'^#\s+(.+)$',
                content,
                re.MULTILINE
            )
            title = (
                title_match.group(1)
                if title_match
                else md_file.stem
            )

            # Determine section from filename
            section = md_file.stem.replace('-', ' ')

            # Create document
            doc = Document(
                id=md_file.stem,
                title=title,
                content=content,
                filepath=str(md_file),
                section=section
            )

            self.vector_store.add_document(doc)

        print(f"Loaded {len(self.vector_store.documents)} "
              f"documents")

    def ask(
        self,
        question: str,
        include_memory: bool = True
    ) -> str:
        """
        Answer a question about the documentation.

        Args:
            question: User's question
            include_memory: Include conversation history

        Returns:
            Answer text
        """
        print(f"\nQuestion: {question}")
        print("-" * 60)

        # Step 1: Route query to appropriate section
        section = self.router.route(question)
        if section:
            print(f"[Router] Directed to section: {section}")
        else:
            print("[Router] Searching all sections")

        # Step 2: Retrieve relevant documents (RAG)
        results = self.vector_store.search(
            question,
            top_k=3,
            section_filter=section
        )

        print(f"[RAG] Found {len(results)} relevant docs:")
        for doc, score in results:
            print(f"  - {doc.title} (score: {score:.3f})")

        # Step 3: Build context from retrieved docs
        context_parts = []
        doc_titles = []

        for doc, score in results:
            if score > 0.1:  # Minimum relevance threshold
                context_parts.append(
                    f"# {doc.title}\n\n{doc.content}"
                )
                doc_titles.append(doc.title)

        context = "\n\n---\n\n".join(context_parts)

        # Step 4: Add conversation memory
        memory_context = ""
        if include_memory:
            memory_context = self.memory.get_context(
                max_chars=800
            )
            if memory_context:
                print("[Memory] Including conversation "
                      "history")

        # Step 5: Generate answer with LLM
        answer = self._generate_answer(
            question,
            context,
            memory_context
        )

        # Step 6: Update memory
        self.memory.add_turn(question, answer, doc_titles)

        return answer

    def _generate_answer(
        self,
        question: str,
        context: str,
        memory_context: str
    ) -> str:
        """Generate answer using LLM with retrieved context."""
        system_prompt = """You are a helpful documentation
assistant for Python's asyncio library.

Answer questions based on the provided documentation
context. Be:
- Accurate: Only use info from the docs
- Concise: Keep answers under 150 words
- Practical: Include code examples when helpful
- Clear: Explain technical concepts simply

If the docs don't contain the answer, say so."""

        user_prompt = f"""
{memory_context}

Documentation context:
{context[:4000]}

Question: {question}

Answer:"""

        answer = self.client.complete(
            prompt=user_prompt.strip(),
            system=system_prompt.strip(),
            temperature=0.3,
            max_tokens=500
        )

        return answer.strip()

    def chat(self):
        """Interactive chat interface."""
        print("=" * 60)
        print("Documentation Q&A System")
        print("Python Asyncio Documentation Assistant")
        print("=" * 60)
        print("\nType 'quit' to exit, 'clear' to clear "
              "memory\n")

        while True:
            try:
                question = input("\nYou: ").strip()

                if not question:
                    continue

                if question.lower() in ['quit', 'exit', 'q']:
                    print("\nGoodbye!")
                    break

                if question.lower() == 'clear':
                    self.memory.clear()
                    print("Memory cleared.")
                    continue

                answer = self.ask(question)

                print(f"\nAssistant: {answer}")
                print()

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")

    def demo(self):
        """Run a demo with sample questions."""
        print("=" * 60)
        print("DEMO: Documentation Q&A System")
        print("=" * 60)

        questions = [
            "What is asyncio and when should I use it?",
            "How do I create and run a coroutine?",
            "What's the difference between tasks and "
            "coroutines?",
            "How can I run multiple tasks concurrently?",
            "What are common asyncio performance pitfalls?",
        ]

        for i, question in enumerate(questions, 1):
            print(f"\n{'=' * 60}")
            print(f"QUESTION {i}/{len(questions)}")
            print('=' * 60)

            answer = self.ask(question)

            print(f"\nAssistant: {answer}")

            if i < len(questions):
                input("\n[Press Enter for next question]")


# ============================================================
# MAIN
# ============================================================

def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Documentation Q&A System"
    )
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run demo with sample questions'
    )
    parser.add_argument(
        '--docs',
        default='docs',
        help='Path to documentation directory'
    )

    args = parser.parse_args()

    # Resolve docs path relative to this script
    script_dir = Path(__file__).parent
    docs_dir = script_dir / args.docs

    # Create system
    system = DocumentationQASystem(str(docs_dir))

    # Run demo or interactive chat
    if args.demo:
        system.demo()
    else:
        system.chat()


if __name__ == "__main__":
    main()
