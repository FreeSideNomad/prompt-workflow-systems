"""Shared type definitions for workflow examples."""

from enum import Enum
from typing import Dict, Any, Optional
from pydantic import BaseModel


class Role(str, Enum):
    """Message role in conversation."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseModel):
    """A single message in a conversation."""

    role: Role
    content: str
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        use_enum_values = True


class CompletionResponse(BaseModel):
    """Response from LLM completion."""

    content: str
    model: str
    tokens_used: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
