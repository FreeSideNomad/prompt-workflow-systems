#!/usr/bin/env python3
"""Quick test of PromptClient with o4-mini."""

import os
from dotenv import load_dotenv
from common import create_client

# Load environment variables from .env file
load_dotenv()

# Test with environment variables
print(f"API Key set: {bool(os.getenv('PROMPT_API_KEY'))}")
print(f"Model: {os.getenv('PROMPT_API_MODEL')}")

client = create_client()
print(f"Client type: {type(client).__name__}")

# Simple test
response = client.complete(
    "What is 2+2? Answer with just the number."
)

print(f"\nResponse: {response}")
print("\n✅ SUCCESS!")
