"""
Unified LLM client supporting Anthropic and OpenAI.

Usage:
    import os
    os.environ["PROMPT_API_KEY"] = "your-key"
    os.environ["PROMPT_API_MODEL"] = "claude-sonnet-4"

    client = create_client()
    response = client.complete("What is 2+2?")
    print(response)
"""

import os
from typing import Protocol, Optional, List
from anthropic import Anthropic
from openai import OpenAI
from .types import CompletionResponse


class PromptClient(Protocol):
    """Protocol defining the unified LLM client interface."""

    def complete(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> str:
        """
        Generate a completion for the given prompt.

        Args:
            prompt: User message/prompt
            system: Optional system message
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response
        """
        ...

    def complete_with_metadata(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> CompletionResponse:
        """
        Generate completion with full metadata.

        Returns:
            CompletionResponse with content and metadata
        """
        ...


class AnthropicClient:
    """Anthropic Claude client implementation."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv(
            "PROMPT_API_KEY"
        )
        self.model = model or os.getenv(
            "PROMPT_API_MODEL",
            "claude-sonnet-4-20250514"
        )

        if not self.api_key:
            raise ValueError(
                "PROMPT_API_KEY environment variable not set"
            )

        self.client = Anthropic(api_key=self.api_key)

    def complete(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> str:
        """Generate completion using Claude."""
        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }

        if system:
            kwargs["system"] = system

        response = self.client.messages.create(**kwargs)
        return response.content[0].text

    def complete_with_metadata(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> CompletionResponse:
        """Generate completion with metadata."""
        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }

        if system:
            kwargs["system"] = system

        response = self.client.messages.create(**kwargs)

        return CompletionResponse(
            content=response.content[0].text,
            model=response.model,
            tokens_used=response.usage.input_tokens
                        + response.usage.output_tokens,
            metadata={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "stop_reason": response.stop_reason,
            }
        )


class OpenAIClient:
    """OpenAI GPT client implementation."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv(
            "PROMPT_API_KEY"
        )
        self.model = model or os.getenv(
            "PROMPT_API_MODEL",
            "gpt-4o"
        )

        if not self.api_key:
            raise ValueError(
                "PROMPT_API_KEY environment variable not set"
            )

        self.client = OpenAI(api_key=self.api_key)

    def complete(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> str:
        """Generate completion using GPT."""
        messages = []

        if system:
            messages.append({
                "role": "system",
                "content": system
            })

        messages.append({"role": "user", "content": prompt})

        # o-series models use max_completion_tokens
        # and don't support custom temperature
        kwargs = {
            "model": self.model,
            "messages": messages,
        }

        is_o_series = ("o1" in self.model or
                       "o4" in self.model)

        if is_o_series:
            kwargs["max_completion_tokens"] = max_tokens
            # o-series only supports temperature=1
        else:
            kwargs["max_tokens"] = max_tokens
            kwargs["temperature"] = temperature

        response = self.client.chat.completions.create(**kwargs)

        return response.choices[0].message.content

    def complete_with_metadata(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> CompletionResponse:
        """Generate completion with metadata."""
        messages = []

        if system:
            messages.append({
                "role": "system",
                "content": system
            })

        messages.append({"role": "user", "content": prompt})

        # o-series models use max_completion_tokens
        # and don't support custom temperature
        kwargs = {
            "model": self.model,
            "messages": messages,
        }

        is_o_series = ("o1" in self.model or
                       "o4" in self.model)

        if is_o_series:
            kwargs["max_completion_tokens"] = max_tokens
            # o-series only supports temperature=1
        else:
            kwargs["max_tokens"] = max_tokens
            kwargs["temperature"] = temperature

        response = self.client.chat.completions.create(**kwargs)

        return CompletionResponse(
            content=response.choices[0].message.content,
            model=response.model,
            tokens_used=response.usage.total_tokens,
            metadata={
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": (
                    response.usage.completion_tokens
                ),
                "finish_reason": (
                    response.choices[0].finish_reason
                ),
            }
        )


def create_client(
    api_key: Optional[str] = None,
    model: Optional[str] = None,
) -> PromptClient:
    """
    Factory function to create appropriate LLM client.

    Reads PROMPT_API_MODEL env var to determine provider:
    - "claude*" -> AnthropicClient
    - "gpt*" -> OpenAIClient

    Args:
        api_key: Optional API key (otherwise from env)
        model: Optional model name (otherwise from env)

    Returns:
        Configured PromptClient instance

    Raises:
        ValueError: If model type cannot be determined
    """
    model_name = model or os.getenv("PROMPT_API_MODEL", "")

    if not model_name:
        raise ValueError(
            "PROMPT_API_MODEL environment variable not set. "
            "Set to 'claude-*' or 'gpt-*'"
        )

    model_lower = model_name.lower()

    if "claude" in model_lower:
        return AnthropicClient(api_key=api_key, model=model)
    elif ("gpt" in model_lower) or ("o4" in model_lower):
        return OpenAIClient(api_key=api_key, model=model)
    else:
        raise ValueError(
            f"Unknown model type: {model_name}. "
            "Expected 'claude-*' or 'gpt-*'"
        )
