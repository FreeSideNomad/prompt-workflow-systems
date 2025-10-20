"""Test the PromptClient abstraction."""

import os
import pytest
from common import create_client, AnthropicClient, OpenAIClient


def test_create_client_requires_model():
    """Test that create_client raises error without model."""
    # Clear env var temporarily
    original = os.environ.get("PROMPT_API_MODEL")
    if "PROMPT_API_MODEL" in os.environ:
        del os.environ["PROMPT_API_MODEL"]

    with pytest.raises(ValueError, match="not set"):
        create_client()

    # Restore
    if original:
        os.environ["PROMPT_API_MODEL"] = original


def test_create_client_anthropic():
    """Test creating Anthropic client."""
    # Skip if no API key
    if not os.getenv("PROMPT_API_KEY"):
        pytest.skip("PROMPT_API_KEY not set")

    client = create_client(model="claude-sonnet-4")
    assert isinstance(client, AnthropicClient)


def test_create_client_openai():
    """Test creating OpenAI client."""
    # Skip if no API key
    if not os.getenv("PROMPT_API_KEY"):
        pytest.skip("PROMPT_API_KEY not set")

    client = create_client(model="gpt-4o")
    assert isinstance(client, OpenAIClient)


def test_client_complete():
    """Test basic completion works."""
    # Skip if no API key
    if not os.getenv("PROMPT_API_KEY"):
        pytest.skip("PROMPT_API_KEY not set")

    client = create_client()
    response = client.complete(
        "What is 2+2? Answer with just the number.",
        temperature=0.0,
        max_tokens=10
    )

    assert response is not None
    assert len(response) > 0
    assert "4" in response


def test_client_complete_with_system():
    """Test completion with system prompt."""
    # Skip if no API key
    if not os.getenv("PROMPT_API_KEY"):
        pytest.skip("PROMPT_API_KEY not set")

    client = create_client()
    response = client.complete(
        "What's the capital?",
        system="You are a geography expert. User asks "
               "about France.",
        temperature=0.0,
        max_tokens=20
    )

    assert response is not None
    assert "Paris" in response


def test_client_metadata():
    """Test completion with metadata."""
    # Skip if no API key
    if not os.getenv("PROMPT_API_KEY"):
        pytest.skip("PROMPT_API_KEY not set")

    client = create_client()
    result = client.complete_with_metadata(
        "Say 'hello'",
        temperature=0.0,
        max_tokens=10
    )

    assert result.content is not None
    assert result.model is not None
    assert result.tokens_used is not None
    assert result.tokens_used > 0
