"""Test the PromptClient abstraction."""

import os
import pytest
from common import (
    create_client,
    AnthropicClient,
    OpenAIClient,
)
from common.types import CompletionResponse


def test_create_client_requires_model():
    """Test that create_client raises error without model."""
    original = os.environ.get("PROMPT_API_MODEL")
    if "PROMPT_API_MODEL" in os.environ:
        del os.environ["PROMPT_API_MODEL"]

    with pytest.raises(
        ValueError, match="PROMPT_API_MODEL.*not set"
    ):
        create_client()

    if original:
        os.environ["PROMPT_API_MODEL"] = original


def test_create_client_requires_api_key():
    """Test that clients require API key."""
    original = os.environ.get("PROMPT_API_KEY")
    if "PROMPT_API_KEY" in os.environ:
        del os.environ["PROMPT_API_KEY"]

    with pytest.raises(
        ValueError, match="PROMPT_API_KEY.*not set"
    ):
        create_client(model="claude-sonnet-4")

    if original:
        os.environ["PROMPT_API_KEY"] = original


def test_create_client_anthropic():
    """Test creating Anthropic client."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="claude-sonnet-4")
    assert isinstance(client, AnthropicClient)
    assert client.model == "claude-sonnet-4"


def test_create_client_openai():
    """Test creating OpenAI client."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="gpt-4o")
    assert isinstance(client, OpenAIClient)
    assert client.model == "gpt-4o"


def test_create_client_o4_model():
    """Test creating OpenAI client with o4 model."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="o4-mini")
    assert isinstance(client, OpenAIClient)
    assert client.model == "o4-mini"


def test_create_client_unknown_model():
    """Test that unknown model raises error."""
    with pytest.raises(ValueError, match="Unknown model type"):
        create_client(
            api_key="test-key", model="unknown-model"
        )


def test_client_complete():
    """Test basic completion works."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client()
    response = client.complete(
        "What is 2+2? Answer with just the number.",
        temperature=0.0,
        max_tokens=10,
    )

    assert response is not None
    assert len(response) > 0
    assert "4" in response


def test_client_complete_with_system():
    """Test completion with system prompt."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client()
    response = client.complete(
        "What's the capital?",
        system="You are a geography expert. "
        "User asks about France.",
        temperature=0.0,
        max_tokens=20,
    )

    assert response is not None
    assert "Paris" in response


def test_client_metadata():
    """Test completion with metadata."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client()
    result = client.complete_with_metadata(
        "Say 'hello'", temperature=0.0, max_tokens=10
    )

    assert isinstance(result, CompletionResponse)
    assert result.content is not None
    assert result.model is not None
    assert result.tokens_used is not None
    assert result.tokens_used > 0
    assert "input_tokens" in result.metadata
    assert "output_tokens" in result.metadata


def test_anthropic_client_type():
    """Test creating AnthropicClient doesn't crash."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="claude-sonnet-4")
    assert isinstance(client, AnthropicClient)
    assert client.model == "claude-sonnet-4"
    # Note: Not actually calling API due to OpenAI key


def test_openai_client_complete():
    """Test OpenAIClient.complete()."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="gpt-4o")
    result = client.complete(
        "Say hello", temperature=0.5, max_tokens=100
    )

    assert result is not None
    assert len(result) > 0


def test_anthropic_client_model_check():
    """Test Anthropic client model string detection."""
    # Just test that we can instantiate with API key
    client = create_client(
        api_key="test-key", model="claude-3-opus"
    )
    assert isinstance(client, AnthropicClient)
    assert "claude" in client.model


def test_openai_client_with_system():
    """Test OpenAI with system prompt."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="gpt-4o")
    result = client.complete(
        "What's the capital?",
        system="Expert on France",
        temperature=0.0,
        max_tokens=20,
    )

    assert result is not None
    assert "Paris" in result


def test_completion_response_type():
    """Test CompletionResponse type."""
    response = CompletionResponse(
        content="test",
        model="gpt-4o",
        tokens_used=10,
        metadata={"input_tokens": 5, "output_tokens": 5},
    )
    assert response.content == "test"
    assert response.model == "gpt-4o"
    assert response.tokens_used == 10
    assert response.metadata["input_tokens"] == 5


def test_openai_client_metadata():
    """Test OpenAI with metadata."""
    # Ensure API key is set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"

    client = create_client(model="gpt-4o")
    result = client.complete_with_metadata(
        "Say hello", temperature=0.0, max_tokens=10
    )

    assert isinstance(result, CompletionResponse)
    assert result.content is not None
    assert result.model is not None
    assert result.tokens_used > 0
    assert result.metadata["input_tokens"] > 0
    assert result.metadata["output_tokens"] > 0
    assert result.metadata["finish_reason"] is not None


def test_o_series_model_detection():
    """Test o-series models are detected correctly."""
    # Test that o1 and o4 models are recognized
    o1_client = create_client(
        api_key="test-key", model="o1-preview"
    )
    assert isinstance(o1_client, OpenAIClient)

    o4_client = create_client(
        api_key="test-key", model="o4-mini"
    )
    assert isinstance(o4_client, OpenAIClient)


def test_create_client_from_env():
    """Test create_client uses env vars."""
    # Ensure env vars are set
    assert os.getenv(
        "PROMPT_API_KEY"
    ), "PROMPT_API_KEY must be set"
    assert os.getenv(
        "PROMPT_API_MODEL"
    ), "PROMPT_API_MODEL must be set"

    client = create_client()
    assert client is not None

    # Test it actually works
    result = client.complete(
        "Say test", temperature=0.0, max_tokens=10
    )
    assert result is not None
