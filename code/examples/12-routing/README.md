# Routing Pattern

## Overview

The Routing pattern dynamically directs requests to
specialized handlers based on semantic classification of
intent, enabling modular and scalable multi-capability
systems.

## Examples

### basic_routing.py
Demonstrates routing user requests to specialized
handlers.

```bash
python basic_routing.py
```

**Expected behavior:**
- Router classifies user intent
- Request is routed to appropriate specialized handler
- Each handler processes its domain-specific requests

## Key Concepts

1. **Router**: Classifies incoming requests and maps to
   handlers
2. **Routes**: Intent definitions with keywords and
   handlers
3. **Handlers**: Specialized agents for specific request
   types

## When to Use

- System handles diverse request types
- Need specialized processing for each category
- Want modular, maintainable multi-capability system
- Adding new capabilities should be simple

## When NOT to Use

- Simple single-purpose systems
- All requests require same processing
- Classification overhead exceeds benefits
- Request types are not clearly separable

## Pattern Reference

Full documentation: `research/03a-patterns-gof-formatted/
12-routing.md`
