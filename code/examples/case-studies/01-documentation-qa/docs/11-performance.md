# Performance Optimization

## Overview

This guide covers techniques for optimizing asyncio
application performance, identifying bottlenecks, and
achieving maximum throughput.

## Understanding Async Performance

### What Asyncio Optimizes

Asyncio excels at:
- I/O-bound operations (network, disk, database)
- High concurrency with many connections
- Operations that wait frequently

Asyncio does NOT help with:
- CPU-bound operations
- Pure computation
- Synchronous blocking code

## Profiling Async Code

### Enable Debug Mode

```python
import asyncio

asyncio.run(main(), debug=True)
```

This reports:
- Slow callbacks (> 100ms)
- Tasks destroyed without being awaited
- Resource warnings

### Using cProfile

```python
import cProfile
import pstats

def profile_async():
    cProfile.run(
        'asyncio.run(main())',
        'profile_stats'
    )

    stats = pstats.Stats('profile_stats')
    stats.sort_stats('cumulative')
    stats.print_stats(20)
```

### Custom Timing

```python
import time

async def timed_operation(name):
    start = time.perf_counter()

    result = await operation()

    duration = time.perf_counter() - start
    print(f"{name} took {duration:.3f}s")

    return result
```

## Optimization Techniques

### 1. Batch Operations

Instead of:

```python
# Slow: sequential processing
for item in items:
    result = await process_item(item)
```

Use:

```python
# Fast: concurrent processing
results = await asyncio.gather(
    *[process_item(item) for item in items]
)
```

### 2. Limit Concurrency

```python
async def process_with_limit(items, max_concurrent=10):
    semaphore = asyncio.Semaphore(max_concurrent)

    async def limited_process(item):
        async with semaphore:
            return await process_item(item)

    return await asyncio.gather(
        *[limited_process(item) for item in items]
    )
```

### 3. Use Connection Pooling

```python
# Slow: create connection per request
async def fetch_data(id):
    conn = await create_connection()
    result = await conn.query(id)
    await conn.close()
    return result

# Fast: reuse connections
pool = await create_pool(size=10)

async def fetch_data(id):
    async with pool.acquire() as conn:
        return await conn.query(id)
```

### 4. Reduce Context Switching

```python
# Slow: too many small awaits
async def process():
    for i in range(1000):
        await tiny_operation(i)

# Fast: batch when possible
async def process():
    batch = []
    for i in range(1000):
        batch.append(i)
        if len(batch) >= 100:
            await process_batch(batch)
            batch = []
    if batch:
        await process_batch(batch)
```

### 5. Cache Expensive Operations

```python
from functools import lru_cache

# Cache synchronous expensive operations
@lru_cache(maxsize=1000)
def expensive_computation(data):
    # CPU-intensive work
    return result

async def process_with_cache(data):
    # Run cached computation in executor
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None,
        expensive_computation,
        data
    )
    return result
```

## Memory Optimization

### 1. Use Generators for Large Datasets

```python
# Memory inefficient
async def load_all_items():
    items = await fetch_all()  # Loads everything
    for item in items:
        await process(item)

# Memory efficient
async def load_items_streaming():
    async for item in fetch_streaming():
        await process(item)
```

### 2. Limit Queue Sizes

```python
# Unbounded queue can grow indefinitely
queue = asyncio.Queue()

# Bounded queue provides backpressure
queue = asyncio.Queue(maxsize=1000)
```

### 3. Clean Up Resources

```python
async def proper_cleanup():
    resource = await acquire_resource()
    try:
        await use_resource(resource)
    finally:
        await resource.close()  # Always clean up
```

## CPU-Bound Optimization

### Use ProcessPoolExecutor

```python
from concurrent.futures import ProcessPoolExecutor
import multiprocessing

async def cpu_intensive_task(data):
    loop = asyncio.get_event_loop()

    with ProcessPoolExecutor(
        max_workers=multiprocessing.cpu_count()
    ) as executor:
        result = await loop.run_in_executor(
            executor,
            cpu_bound_function,
            data
        )

    return result

def cpu_bound_function(data):
    # Heavy computation here
    return processed_data
```

## Network Optimization

### 1. HTTP Connection Pooling

```python
import aiohttp

# Reuse session for connection pooling
session = aiohttp.ClientSession(
    connector=aiohttp.TCPConnector(
        limit=100,  # Max connections
        limit_per_host=30
    )
)

async def fetch_url(url):
    async with session.get(url) as response:
        return await response.text()
```

### 2. DNS Caching

```python
from aiohttp.resolver import AsyncResolver
from aiohttp import TCPConnector

resolver = AsyncResolver()
connector = TCPConnector(
    resolver=resolver,
    ttl_dns_cache=300  # Cache DNS for 5 minutes
)

session = aiohttp.ClientSession(connector=connector)
```

### 3. Keep-Alive Connections

```python
# Keep connections alive
connector = aiohttp.TCPConnector(
    keepalive_timeout=30,
    force_close=False
)
```

## Database Optimization

### 1. Use Connection Pools

```python
import asyncpg

# Create pool once
pool = await asyncpg.create_pool(
    database='mydb',
    min_size=10,
    max_size=20
)

# Use pool for queries
async def query_user(user_id):
    async with pool.acquire() as conn:
        return await conn.fetchrow(
            'SELECT * FROM users WHERE id = $1',
            user_id
        )
```

### 2. Batch Database Operations

```python
# Slow: individual inserts
for item in items:
    await conn.execute(
        'INSERT INTO table VALUES ($1, $2)',
        item.id,
        item.value
    )

# Fast: batch insert
await conn.executemany(
    'INSERT INTO table VALUES ($1, $2)',
    [(item.id, item.value) for item in items]
)
```

## Benchmarking

### Simple Benchmark

```python
import time
import statistics

async def benchmark(coro, iterations=100):
    times = []

    for _ in range(iterations):
        start = time.perf_counter()
        await coro()
        duration = time.perf_counter() - start
        times.append(duration)

    print(f"Mean: {statistics.mean(times):.3f}s")
    print(f"Median: {statistics.median(times):.3f}s")
    print(f"Std Dev: {statistics.stdev(times):.3f}s")
    print(f"Min: {min(times):.3f}s")
    print(f"Max: {max(times):.3f}s")
```

### Load Testing

```python
async def load_test(num_requests=1000):
    start = time.perf_counter()

    tasks = [
        make_request(i) for i in range(num_requests)
    ]

    results = await asyncio.gather(
        *tasks,
        return_exceptions=True
    )

    duration = time.perf_counter() - start

    successes = sum(
        1 for r in results
        if not isinstance(r, Exception)
    )
    failures = len(results) - successes

    print(f"Total time: {duration:.2f}s")
    print(f"Requests/sec: {num_requests/duration:.2f}")
    print(f"Successes: {successes}")
    print(f"Failures: {failures}")
```

## Common Performance Pitfalls

### 1. Not Using gather() for Concurrent Tasks

```python
# Slow
result1 = await task1()
result2 = await task2()  # Waits for task1

# Fast
result1, result2 = await asyncio.gather(
    task1(),
    task2()
)
```

### 2. Blocking the Event Loop

```python
# BAD: blocks event loop
async def bad():
    time.sleep(5)  # Blocks everything!

# GOOD: uses async sleep
async def good():
    await asyncio.sleep(5)  # Allows other tasks
```

### 3. Creating Too Many Tasks

```python
# Bad: creates millions of tasks
tasks = [process(i) for i in range(1_000_000)]
await asyncio.gather(*tasks)

# Good: limit concurrency
semaphore = asyncio.Semaphore(100)

async def limited_process(i):
    async with semaphore:
        return await process(i)

results = await asyncio.gather(
    *[limited_process(i) for i in range(1_000_000)]
)
```

## Monitoring Production Performance

### Key Metrics

Track these in production:
- Request latency (p50, p95, p99)
- Throughput (requests per second)
- Error rate
- Active connections
- Queue depths
- Memory usage
- CPU usage

### Example Monitoring

```python
import time
from collections import defaultdict

class Metrics:
    def __init__(self):
        self.request_times = defaultdict(list)
        self.request_counts = defaultdict(int)
        self.error_counts = defaultdict(int)

    async def track_request(self, name, coro):
        start = time.perf_counter()

        try:
            result = await coro
            self.request_counts[name] += 1
            return result
        except Exception as e:
            self.error_counts[name] += 1
            raise
        finally:
            duration = time.perf_counter() - start
            self.request_times[name].append(duration)

    def report(self):
        for name in self.request_counts:
            times = self.request_times[name]
            count = self.request_counts[name]
            errors = self.error_counts[name]

            avg = statistics.mean(times)
            p95 = statistics.quantiles(times, n=20)[18]

            print(f"{name}:")
            print(f"  Count: {count}")
            print(f"  Errors: {errors}")
            print(f"  Avg: {avg:.3f}s")
            print(f"  P95: {p95:.3f}s")
```

## Best Practices Summary

1. Profile before optimizing
2. Use gather() for concurrent operations
3. Limit concurrency with semaphores
4. Use connection pools
5. Batch database and network operations
6. Cache expensive computations
7. Use executors for CPU-bound work
8. Monitor production performance
9. Set appropriate timeouts
10. Test under realistic load
