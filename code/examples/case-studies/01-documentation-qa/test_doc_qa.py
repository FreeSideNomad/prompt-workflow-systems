#!/usr/bin/env python3
"""
Tests for Documentation Q&A System

Smoke tests covering core functionality:
- Document loading
- Vector search
- Memory management
- Query routing
- Basic Q&A flow
"""

import sys
import os
from pathlib import Path

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../../..")
)

from doc_qa_system import (
    Document,
    simple_tokenize,
    compute_similarity,
    SimpleVectorStore,
    ConversationMemory,
    QueryRouter,
    DocumentationQASystem,
)


# ============================================================
# TOKENIZATION AND SIMILARITY TESTS
# ============================================================

def test_simple_tokenize():
    """Test basic tokenization."""
    text = "Hello, World! This is a test."
    tokens = simple_tokenize(text)

    assert "hello" in tokens
    assert "world" in tokens
    assert "test" in tokens
    assert len(tokens) == 6


def test_compute_similarity():
    """Test similarity computation."""
    query_tokens = ["asyncio", "event", "loop"]
    doc_tokens = ["asyncio", "event", "loop", "python"]

    score = compute_similarity(query_tokens, doc_tokens)

    assert score > 0
    assert score <= 1.0


def test_compute_similarity_no_overlap():
    """Test similarity with no overlap."""
    query_tokens = ["foo", "bar"]
    doc_tokens = ["baz", "qux"]

    score = compute_similarity(query_tokens, doc_tokens)

    assert score == 0.0


# ============================================================
# VECTOR STORE TESTS
# ============================================================

def test_vector_store_add_document():
    """Test adding documents to vector store."""
    store = SimpleVectorStore()

    doc = Document(
        id="test-doc",
        title="Test Document",
        content="This is a test document about asyncio",
        filepath="/test/path",
        section="test"
    )

    store.add_document(doc)

    assert len(store.documents) == 1
    assert store.documents[0].id == "test-doc"


def test_vector_store_search():
    """Test basic vector search."""
    store = SimpleVectorStore()

    # Add test documents
    docs = [
        Document(
            id="doc1",
            title="Asyncio Introduction",
            content="Asyncio is a Python library for "
                   "asynchronous programming",
            filepath="/test/doc1",
            section="introduction"
        ),
        Document(
            id="doc2",
            title="Event Loop",
            content="The event loop is the core of asyncio",
            filepath="/test/doc2",
            section="event loop"
        ),
        Document(
            id="doc3",
            title="Unrelated Topic",
            content="This document is about something else",
            filepath="/test/doc3",
            section="other"
        ),
    ]

    for doc in docs:
        store.add_document(doc)

    # Search for asyncio-related content
    results = store.search("asyncio event loop", top_k=2)

    assert len(results) <= 2
    assert all(isinstance(r[0], Document) for r in results)
    assert all(isinstance(r[1], float) for r in results)

    # Top result should be relevant
    top_doc, top_score = results[0]
    assert "asyncio" in top_doc.content.lower()


def test_vector_store_section_filter():
    """Test filtering by section."""
    store = SimpleVectorStore()

    docs = [
        Document(
            id="intro",
            title="Introduction",
            content="Asyncio introduction with event loop",
            filepath="/intro",
            section="introduction"
        ),
        Document(
            id="loop",
            title="Event Loop",
            content="Event loop detailed documentation",
            filepath="/loop",
            section="event loop"
        ),
    ]

    for doc in docs:
        store.add_document(doc)

    # Search with section filter
    results = store.search(
        "event loop",
        top_k=5,
        section_filter="event loop"
    )

    # Should only return docs from "event loop" section
    assert len(results) > 0
    assert all(
        "event loop" in doc.section.lower()
        for doc, score in results
    )


# ============================================================
# MEMORY TESTS
# ============================================================

def test_conversation_memory_add_turn():
    """Test adding conversation turns."""
    memory = ConversationMemory(max_turns=3)

    memory.add_turn(
        question="What is asyncio?",
        answer="Asyncio is a Python library...",
        context_used=["doc1"]
    )

    assert len(memory.turns) == 1
    assert memory.turns[0].question == "What is asyncio?"


def test_conversation_memory_max_turns():
    """Test memory respects max turns limit."""
    memory = ConversationMemory(max_turns=3)

    # Add 5 turns
    for i in range(5):
        memory.add_turn(
            question=f"Question {i}",
            answer=f"Answer {i}",
            context_used=[]
        )

    # Should only keep last 3
    assert len(memory.turns) == 3
    assert memory.turns[0].question == "Question 2"
    assert memory.turns[-1].question == "Question 4"


def test_conversation_memory_get_context():
    """Test getting conversation context."""
    memory = ConversationMemory(max_turns=5)

    memory.add_turn(
        question="What is asyncio?",
        answer="Asyncio is a library for async code.",
        context_used=[]
    )

    context = memory.get_context()

    assert "Previous conversation:" in context
    assert "What is asyncio?" in context
    assert "Asyncio is a library" in context


def test_conversation_memory_clear():
    """Test clearing memory."""
    memory = ConversationMemory()

    memory.add_turn(
        question="Test",
        answer="Test answer",
        context_used=[]
    )

    assert len(memory.turns) > 0

    memory.clear()

    assert len(memory.turns) == 0


# ============================================================
# ROUTER TESTS
# ============================================================

def test_query_router_basic():
    """Test basic query routing."""
    from unittest.mock import Mock

    mock_client = Mock()
    router = QueryRouter(mock_client)

    # Test routing to coroutines section
    section = router.route(
        "How do I define an async function?"
    )

    assert section == "coroutines"


def test_query_router_tasks():
    """Test routing to tasks section."""
    from unittest.mock import Mock

    mock_client = Mock()
    router = QueryRouter(mock_client)

    section = router.route(
        "How do I run tasks concurrently?"
    )

    assert section == "tasks"


def test_query_router_no_match():
    """Test routing with no clear match."""
    from unittest.mock import Mock

    mock_client = Mock()
    router = QueryRouter(mock_client)

    section = router.route("Tell me about xyz")

    # Should return None for no match
    assert section is None


# ============================================================
# INTEGRATION TESTS
# ============================================================

def test_system_initialization():
    """Test system initializes correctly."""
    script_dir = Path(__file__).parent
    docs_dir = script_dir / "docs"

    if not docs_dir.exists():
        # Skip if docs don't exist
        return

    # Set env var for testing
    os.environ.setdefault("PROMPT_API_MODEL", "gpt-4.1")
    os.environ.setdefault("PROMPT_API_KEY", "test-key")

    try:
        system = DocumentationQASystem(str(docs_dir))

        # Should have loaded documents
        assert len(system.vector_store.documents) > 0

        # Should have initialized components
        assert system.memory is not None
        assert system.router is not None
        assert system.client is not None
    except ValueError as e:
        if "API" in str(e):
            # Skip if API config not available
            return
        raise


def test_system_components_integration():
    """Test that all components work together."""
    from unittest.mock import Mock, MagicMock

    # Set env vars for testing
    os.environ.setdefault("PROMPT_API_MODEL", "gpt-4.1")
    os.environ.setdefault("PROMPT_API_KEY", "test-key")

    # Create system with mocked client
    script_dir = Path(__file__).parent
    docs_dir = script_dir / "docs"

    if not docs_dir.exists():
        # Create minimal test doc
        docs_dir.mkdir(exist_ok=True)
        test_doc = docs_dir / "test.md"
        test_doc.write_text(
            "# Test\n\nThis is a test document about "
            "asyncio."
        )

    try:
        system = DocumentationQASystem(str(docs_dir))

        # Verify components initialized
        assert system.vector_store is not None
        assert system.memory is not None
        assert system.router is not None

        # Mock the LLM client
        system.client = Mock()
        system.client.complete = MagicMock(
            return_value="Asyncio is a Python library."
        )

        # Test asking a question
        answer = system.ask("What is asyncio?")

        # Should have called LLM
        assert system.client.complete.called

        # Should have gotten an answer
        assert isinstance(answer, str)
        assert len(answer) > 0

        # Memory should have recorded the turn
        assert len(system.memory.turns) == 1

    except ValueError as e:
        if "API" in str(e):
            # Skip if API config not available
            return
        raise
    finally:
        # Cleanup test doc if we created it
        test_doc = docs_dir / "test.md"
        if test_doc.exists():
            test_doc.unlink()


# ============================================================
# RUN TESTS
# ============================================================

def run_tests():
    """Run all tests."""
    import traceback

    tests = [
        ("Tokenization", test_simple_tokenize),
        ("Similarity", test_compute_similarity),
        ("Similarity (no overlap)",
         test_compute_similarity_no_overlap),
        ("Vector Store - Add", test_vector_store_add_document),
        ("Vector Store - Search", test_vector_store_search),
        ("Vector Store - Filter",
         test_vector_store_section_filter),
        ("Memory - Add Turn",
         test_conversation_memory_add_turn),
        ("Memory - Max Turns",
         test_conversation_memory_max_turns),
        ("Memory - Get Context",
         test_conversation_memory_get_context),
        ("Memory - Clear", test_conversation_memory_clear),
        ("Router - Basic", test_query_router_basic),
        ("Router - Tasks", test_query_router_tasks),
        ("Router - No Match", test_query_router_no_match),
        ("System - Init", test_system_initialization),
        ("System - Integration",
         test_system_components_integration),
    ]

    print("=" * 60)
    print("Running Documentation Q&A System Tests")
    print("=" * 60)

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            test_func()
            print(f"✓ {name}")
            passed += 1
        except Exception as e:
            print(f"✗ {name}")
            print(f"  Error: {e}")
            traceback.print_exc()
            failed += 1

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
