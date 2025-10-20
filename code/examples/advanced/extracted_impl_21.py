"""
Extracted from: Reduce Latency
Original length: 289 lines
Language: python

This is the complete implementation referenced in the guide.
"""

"""
Response Caching for Cost and Latency Reduction
Cache LLM responses to avoid redundant API calls for identical or similar prompts.
"""
import hashlib
import time
import json
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import anthropic


@dataclass
class CacheEntry:
    """Represents a cached LLM response."""
    prompt_hash: str
    prompt: str
    response: str
    model: str
    timestamp: datetime
    token_count: int
    cache_hits: int = 0


class CachedLLM:
    """
    LLM client with intelligent response caching.

    Caching strategies:
    1. Exact match caching - Same prompt returns cached response
    2. TTL (Time-To-Live) - Cache entries expire after duration
    3. LRU eviction - Remove least recently used when cache is full
    """

    def __init__(
        self,
        max_cache_size: int = 1000,
        ttl_seconds: int = 3600,
        enable_stats: bool = True
    ):
        """
        Initialize cached LLM client.

        Args:
            max_cache_size: Maximum number of cached responses
            ttl_seconds: Time-to-live for cache entries (default: 1 hour)
            enable_stats: Track cache hit/miss statistics
        """
        self.client = anthropic.Anthropic()
        self.cache: Dict[str, CacheEntry] = {}
        self.max_cache_size = max_cache_size
        self.ttl_seconds = ttl_seconds
        self.enable_stats = enable_stats

        # Statistics
        self.stats = {
            "total_calls": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "tokens_saved": 0,
            "api_calls_saved": 0,
            "cost_saved_usd": 0.0
        }

    def _compute_cache_key(self, prompt: str, model: str) -> str:
        """
        Compute deterministic cache key from prompt and model.

        Args:
            prompt: Input prompt
            model: Model identifier

        Returns:
            Hash string for cache lookup
        """
        # Include model in key to differentiate between model responses
        cache_input = f"{model}::{prompt}"
        return hashlib.sha256(cache_input.encode()).hexdigest()

    def _is_cache_valid(self, entry: CacheEntry) -> bool:
        """
        Check if cache entry is still valid based on TTL.

        Args:
            entry: Cache entry to validate

        Returns:
            True if entry is within TTL window
        """
        age_seconds = (datetime.now() - entry.timestamp).total_seconds()
        return age_seconds < self.ttl_seconds

    def _evict_oldest(self):
        """Remove oldest cache entry when cache is full."""
        if not self.cache:
            return

        # Find entry with oldest timestamp
        oldest_key = min(
            self.cache.keys(),
            key=lambda k: self.cache[k].timestamp
        )

        print(f"⚠️  Cache full. Evicting oldest entry: {oldest_key[:8]}...")
        del self.cache[oldest_key]

    def call(
        self,
        prompt: str,
        model: str = "claude-sonnet-4-5",
        max_tokens: int = 1000
    ) -> str:
        """
        Call LLM with caching.

        Args:
            prompt: Input prompt
            model: Model to use
            max_tokens: Maximum tokens in response

        Returns:
            LLM response (from cache or fresh API call)
        """
        self.stats["total_calls"] += 1

        # Compute cache key
        cache_key = self._compute_cache_key(prompt, model)

        # Check cache
        if cache_key in self.cache:
            entry = self.cache[cache_key]

            # Validate TTL
            if self._is_cache_valid(entry):
                # Cache hit!
                entry.cache_hits += 1
                self.stats["cache_hits"] += 1
                self.stats["tokens_saved"] += entry.token_count
                self.stats["api_calls_saved"] += 1

                # Estimate cost saved (Claude Sonnet 4.5: ~$3 per 1M tokens)
                cost_saved = (entry.token_count / 1_000_000) * 3.0
                self.stats["cost_saved_usd"] += cost_saved

                print(f"✓ Cache HIT ({entry.cache_hits} hits)")
                print(f"  Saved ~{entry.token_count} tokens, ${cost_saved:.4f}")

                return entry.response
            else:
                # Cache entry expired
                print(f"⏰ Cache entry expired (TTL: {self.ttl_seconds}s)")
                del self.cache[cache_key]

        # Cache miss - call API
        self.stats["cache_misses"] += 1
        print(f"✗ Cache MISS - Calling API...")

        start_time = time.time()

        response = self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        duration = time.time() - start_time
        response_text = response.content[0].text

        # Count tokens (approximate)
        token_count = response.usage.input_tokens + response.usage.output_tokens

        print(f"  API call completed in {duration:.2f}s ({token_count} tokens)")

        # Store in cache
        if len(self.cache) >= self.max_cache_size:
            self._evict_oldest()

        self.cache[cache_key] = CacheEntry(
            prompt_hash=cache_key,
            prompt=prompt[:200],  # Store truncated prompt for debugging
            response=response_text,
            model=model,
            timestamp=datetime.now(),
            token_count=token_count,
            cache_hits=0
        )

        return response_text

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache performance statistics.

        Returns:
            Dictionary with cache metrics
        """
        hit_rate = (
            self.stats["cache_hits"] / self.stats["total_calls"] * 100
            if self.stats["total_calls"] > 0 else 0
        )

        return {
            **self.stats,
            "cache_hit_rate_percent": round(hit_rate, 2),
            "cache_size": len(self.cache),
            "max_cache_size": self.max_cache_size
        }

    def print_stats(self):
        """Print formatted cache statistics."""
        stats = self.get_stats()

        print("\n" + "="*70)
        print("CACHE STATISTICS")
        print("="*70)
        print(f"Total Calls:        {stats['total_calls']}")
        print(f"Cache Hits:         {stats['cache_hits']}")
        print(f"Cache Misses:       {stats['cache_misses']}")
        print(f"Hit Rate:           {stats['cache_hit_rate_percent']}%")
        print(f"Cache Size:         {stats['cache_size']}/{stats['max_cache_size']}")
        print(f"\nAPI Calls Saved:    {stats['api_calls_saved']}")
        print(f"Tokens Saved:       {stats['tokens_saved']:,}")
        print(f"Cost Saved:         ${stats['cost_saved_usd']:.4f}")
        print("="*70)

    def clear_cache(self):
        """Clear all cached entries."""
        self.cache.clear()
        print("Cache cleared.")


# Example usage demonstrating caching benefits
if __name__ == "__main__":
    # Initialize cached LLM
    llm = CachedLLM(max_cache_size=100, ttl_seconds=3600)

    print("="*70)
    print("CACHING DEMONSTRATION")
    print("="*70)

    # Simulate repeated queries (common in production)
    queries = [
        "What is Python?",
        "Explain machine learning in simple terms.",
        "What is Python?",  # Duplicate - will hit cache
        "What are the benefits of cloud computing?",
        "Explain machine learning in simple terms.",  # Duplicate - cache hit
        "What is Python?",  # Third time - cache hit
    ]

    print(f"\nExecuting {len(queries)} queries (3 unique, 3 duplicates)...\n")

    for i, query in enumerate(queries, 1):
        print(f"\nQuery {i}: {query}")
        print("-"*70)

        response = llm.call(query)

        print(f"Response preview: {response[:100]}...\n")

    # Print statistics
    llm.print_stats()

    print("\n" + "="*70)
    print("KEY INSIGHTS")
    print("="*70)
    print("""
Caching Benefits:
• Latency: Cache hits return instantly (no API call)
• Cost: Avoid paying for duplicate requests
• Rate limits: Reduce API call volume

When to Cache:
• FAQ systems with repeated questions
• Documentation assistants with common queries
• Multi-user applications with shared knowledge
• Development/testing with repeated prompts

Cache Strategies:
• TTL: Expire entries after time period (handle stale data)
• LRU: Evict least recently used when full
• Semantic: Match similar (not just exact) prompts
• Prompt caching: Use Anthropic's native prompt caching for
  long system prompts
    """)