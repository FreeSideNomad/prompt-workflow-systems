#!/usr/bin/env python3
"""
Basic Memory Patterns example.

Demonstrates short-term buffer memory, summarization memory,
and entity memory for maintaining conversation context.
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


class ConversationBuffer:
    """Simple message buffer for short-term memory."""

    def __init__(self, max_messages: int = 10):
        self.messages: List[Dict[str, str]] = []
        self.max_messages = max_messages

    def add_message(self, role: str, content: str):
        """Add message to buffer."""
        self.messages.append(
            {"role": role, "content": content}
        )

        # Keep only recent messages
        if len(self.messages) > self.max_messages:
            self.messages = (
                self.messages[-self.max_messages:]
            )

    def get_messages(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.messages

    def clear(self):
        """Clear buffer."""
        self.messages = []


class MemoryAgent:
    """Agent with conversation memory."""

    def __init__(self):
        self.client = create_client()
        self.memory = ConversationBuffer(max_messages=6)

    def chat(self, user_message: str) -> str:
        """Chat with memory."""
        print(f"\n[User]: {user_message}")

        # Add user message to memory
        self.memory.add_message("user", user_message)

        # Build context from memory
        conversation = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.memory.get_messages()
        ])

        prompt = f"""You are a helpful assistant with
memory of the conversation. Continue the conversation
naturally.

Conversation history:
{conversation}

Respond as the assistant:"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=512
        )

        # Add assistant response to memory
        self.memory.add_message("assistant", response)

        print(f"[Assistant]: {response}")
        return response


class SummarizingMemory:
    """Compress old messages into summaries."""

    def __init__(self, max_messages: int = 6):
        self.client = create_client()
        self.messages: List[Dict[str, str]] = []
        self.summary: str = ""
        self.max_messages = max_messages

    def add_message(self, role: str, content: str):
        """Add message and summarize if needed."""
        self.messages.append(
            {"role": role, "content": content}
        )

        if len(self.messages) > self.max_messages:
            print(
                "\n[Memory]: Buffer full, creating "
                "summary..."
            )
            # Summarize old messages
            self.summary = self._create_summary()
            # Keep only recent messages
            self.messages = self.messages[-3:]
            print(f"[Memory]: Summary created: "
                  f"{self.summary[:60]}...")

    def _create_summary(self) -> str:
        """Create summary of conversation history."""
        conversation = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.messages[:-3]
        ])

        prompt = f"""Summarize this conversation,
preserving key facts and context:

{conversation}

Provide a concise summary (2-3 sentences):"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=300
        )

        return response.strip()

    def get_context(self) -> str:
        """Get full context (summary + recent msgs)."""
        context = ""
        if self.summary:
            context = (
                f"Previous conversation summary:\n"
                f"{self.summary}\n\n"
            )

        context += "Recent conversation:\n"
        context += "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.messages
        ])

        return context


def demo_buffer_memory():
    """Demonstrate basic buffer memory."""
    print("=" * 70)
    print("EXAMPLE 1: Short-term Buffer Memory")
    print("=" * 70)

    agent = MemoryAgent()

    # Multi-turn conversation
    agent.chat("Hi, my name is Alice.")
    agent.chat("I love pizza and hiking.")
    agent.chat("What's my name?")
    agent.chat("What do I like to do?")

    print("\n" + "-" * 70)
    print("Memory buffer contains last 6 messages")
    print("-" * 70)


def demo_summarization_memory():
    """Demonstrate summarization memory."""
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Summarization Memory")
    print("=" * 70)

    memory = SummarizingMemory(max_messages=6)

    # Simulate conversation
    conversations = [
        ("user", "I'm planning a trip to Paris"),
        ("assistant", "That sounds exciting! When?"),
        ("user", "In June, for 2 weeks"),
        ("assistant", "Great! What interests you?"),
        ("user", "Museums and good restaurants"),
        ("assistant", "I can help with that!"),
        ("user", "Also, I'm vegetarian"),
        ("assistant", "I'll focus on vegetarian options"),
    ]

    print("\nAdding messages to memory...")
    for role, content in conversations:
        print(f"  [{role}]: {content[:50]}...")
        memory.add_message(role, content)

    print("\n" + "-" * 70)
    print("Final context (with summary):")
    print("-" * 70)
    print(memory.get_context())


def demo_entity_memory():
    """Demonstrate entity memory tracking."""
    print("\n\n" + "=" * 70)
    print("EXAMPLE 3: Entity Memory")
    print("=" * 70)

    client = create_client()
    entities: Dict[str, Dict[str, str]] = {}

    conversation = """
user: My friend Bob loves Python programming
assistant: That's great! Python is versatile.
user: He works at TechCorp as a senior dev
assistant: Sounds like he's experienced!
user: Yes, and he has a dog named Max
assistant: Nice! Does Max like walks?
"""

    print("\nExtracting entities from conversation:")
    print(conversation)

    prompt = f"""Extract entities and their attributes
from this conversation. Format as a simple list:

{conversation}

List each entity with its attributes:"""

    response = client.complete(
        prompt=prompt,
        temperature=0.3,
        max_tokens=300
    )

    print("\n" + "-" * 70)
    print("Extracted Entities:")
    print("-" * 70)
    print(response)

    print("\n" + "-" * 70)
    print("Entity memory stores structured facts about")
    print("people, places, and things mentioned in")
    print("conversations for future reference.")
    print("-" * 70)


def main():
    """Run all memory pattern examples."""

    demo_buffer_memory()
    demo_summarization_memory()
    demo_entity_memory()

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print("1. Buffer Memory: Maintains recent messages")
    print("2. Summarization: Compresses old messages")
    print("3. Entity Memory: Tracks structured facts")
    print("=" * 70)


if __name__ == "__main__":
    main()
