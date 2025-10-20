#!/usr/bin/env python3
"""
Basic Routing pattern example.

Demonstrates semantic routing to specialized handlers
based on request classification.
"""

import sys
import os
from typing import List, Callable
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


class Route:
    """Single route definition."""

    def __init__(
        self,
        name: str,
        keywords: List[str],
        handler: Callable
    ):
        self.name = name
        self.keywords = keywords
        self.handler = handler


class SemanticRouter:
    """Route requests to specialized handlers."""

    def __init__(self):
        self.client = create_client()
        self.routes: List[Route] = []
        self.default_handler = None

    def add_route(
        self,
        name: str,
        keywords: List[str],
        handler: Callable
    ):
        """Register a route."""
        route = Route(name, keywords, handler)
        self.routes.append(route)
        return self

    def set_default(self, handler: Callable):
        """Set default handler for unmatched requests."""
        self.default_handler = handler
        return self

    def classify(self, user_input: str) -> str:
        """Classify user intent using LLM."""
        routes_desc = "\n".join([
            f"- {r.name}: {', '.join(r.keywords)}"
            for r in self.routes
        ])

        prompt = f"""Classify this user request into ONE
category:

User request: {user_input}

Available categories:
{routes_desc}

Respond with ONLY the category name (e.g., "code" or
"writing")."""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.0,
            max_tokens=50
        )

        return response.strip()

    def route(self, user_input: str) -> str:
        """Classify and route to handler."""
        # Classify intent
        print(f"Router: Classifying request...")
        intent = self.classify(user_input)
        print(f"Router: Detected intent = '{intent}'")
        print()

        # Find matching route
        for route in self.routes:
            if route.name.lower() == intent.lower():
                print(f"Router: Routing to {route.name} "
                      f"handler")
                print("-" * 60)
                return route.handler(user_input)

        # Fallback to default
        if self.default_handler:
            print(f"Router: Using default handler")
            print("-" * 60)
            return self.default_handler(user_input)

        return "Sorry, I couldn't handle that request."


# Handler functions
def code_handler(request: str) -> str:
    """Handle coding requests."""
    client = create_client()

    prompt = f"""You are a coding expert. Help with this
programming request:

{request}

Provide practical coding assistance:"""

    response = client.complete(
        prompt=prompt,
        temperature=0.5,
        max_tokens=500
    )

    return response


def writing_handler(request: str) -> str:
    """Handle creative writing."""
    client = create_client()

    prompt = f"""You are a creative writing specialist.
Help with this writing request:

{request}

Provide creative writing assistance:"""

    response = client.complete(
        prompt=prompt,
        temperature=0.8,
        max_tokens=500
    )

    return response


def analysis_handler(request: str) -> str:
    """Handle data analysis."""
    client = create_client()

    prompt = f"""You are a data analysis expert. Help with
this analysis request:

{request}

Provide analytical insights:"""

    response = client.complete(
        prompt=prompt,
        temperature=0.3,
        max_tokens=500
    )

    return response


def support_handler(request: str) -> str:
    """Handle support requests."""
    client = create_client()

    prompt = f"""You are a helpful support specialist.
Help with this question:

{request}

Provide clear, helpful guidance:"""

    response = client.complete(
        prompt=prompt,
        temperature=0.5,
        max_tokens=500
    )

    return response


def main():
    """Run routing example."""

    print("=" * 60)
    print("ROUTING PATTERN")
    print("=" * 60)
    print()

    # Create router
    router = SemanticRouter()

    # Register routes
    router.add_route(
        "code",
        ["programming", "debug", "implement", "function",
         "code"],
        code_handler
    ).add_route(
        "writing",
        ["write", "creative", "story", "essay", "article"],
        writing_handler
    ).add_route(
        "analysis",
        ["analyze", "data", "statistics", "trends",
         "metrics"],
        analysis_handler
    ).add_route(
        "support",
        ["help", "how to", "question", "explain",
         "guidance"],
        support_handler
    ).set_default(support_handler)

    print(f"Registered {len(router.routes)} routes:")
    for route in router.routes:
        print(f"  - {route.name}: "
              f"{', '.join(route.keywords[:3])}...")
    print()

    # Test routing
    test_requests = [
        "Debug this Python function that's throwing an "
        "error",
        "Write a short story about AI agents",
        "Analyze the trends in these sales numbers",
        "How do I reset my password?"
    ]

    for i, req in enumerate(test_requests, 1):
        print("=" * 60)
        print(f"REQUEST {i}")
        print("=" * 60)
        print(f"User: {req}")
        print()

        result = router.route(req)

        print()
        print("Response:")
        print("-" * 60)
        print(result[:200] + "..." if len(result) > 200
              else result)
        print()


if __name__ == "__main__":
    main()
