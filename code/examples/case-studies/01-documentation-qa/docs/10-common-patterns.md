# Common Asyncio Patterns

## Overview

This document covers frequently used patterns and
idioms for building robust asyncio applications.

## 1. Request-Response Pattern

### HTTP Client

```python
import aiohttp

async def fetch_url(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()

async def fetch_many(urls):
    tasks = [fetch_url(url) for url in urls]
    results = await asyncio.gather(*tasks)
    return results
```

## 2. Producer-Consumer Pattern

### Single Producer, Multiple Consumers

```python
async def producer(queue, num_items):
    for i in range(num_items):
        item = await generate_item(i)
        await queue.put(item)

    # Signal workers to stop
    for _ in range(num_workers):
        await queue.put(None)

async def consumer(queue, consumer_id):
    while True:
        item = await queue.get()

        if item is None:
            queue.task_done()
            break

        await process_item(item, consumer_id)
        queue.task_done()

async def main():
    queue = asyncio.Queue(maxsize=10)
    num_workers = 3

    await asyncio.gather(
        producer(queue, 100),
        *[consumer(queue, i) for i in range(num_workers)]
    )
```

## 3. Connection Pool Pattern

```python
class ConnectionPool:
    def __init__(self, size=10):
        self.size = size
        self.pool = asyncio.Queue(maxsize=size)
        self.initialized = False

    async def initialize(self):
        for _ in range(self.size):
            conn = await create_connection()
            await self.pool.put(conn)
        self.initialized = True

    async def acquire(self):
        return await self.pool.get()

    async def release(self, conn):
        await self.pool.put(conn)

    async def close_all(self):
        while not self.pool.empty():
            conn = await self.pool.get()
            await conn.close()

# Usage
pool = ConnectionPool(size=5)
await pool.initialize()

conn = await pool.acquire()
try:
    result = await conn.execute(query)
finally:
    await pool.release(conn)
```

## 4. Retry Pattern with Exponential Backoff

```python
async def retry_with_backoff(
    coro,
    max_retries=3,
    initial_delay=1.0,
    backoff_factor=2.0,
    max_delay=60.0
):
    delay = initial_delay

    for attempt in range(max_retries):
        try:
            return await coro()
        except Exception as e:
            if attempt == max_retries - 1:
                raise

            print(f"Attempt {attempt + 1} failed: {e}")
            print(f"Retrying in {delay} seconds...")

            await asyncio.sleep(delay)
            delay = min(delay * backoff_factor, max_delay)

# Usage
result = await retry_with_backoff(
    lambda: fetch_url("http://example.com")
)
```

## 5. Rate Limiting Pattern

```python
class TokenBucket:
    def __init__(self, rate, per):
        self.rate = rate
        self.per = per
        self.allowance = rate
        self.last_check = asyncio.get_event_loop().time()

    async def acquire(self):
        current = asyncio.get_event_loop().time()
        elapsed = current - self.last_check
        self.last_check = current

        # Add tokens based on elapsed time
        self.allowance += elapsed * (self.rate / self.per)

        if self.allowance > self.rate:
            self.allowance = self.rate

        if self.allowance < 1.0:
            sleep_time = (1.0 - self.allowance) * (
                self.per / self.rate
            )
            await asyncio.sleep(sleep_time)
            self.allowance = 0.0
        else:
            self.allowance -= 1.0

# Usage: 10 requests per second
limiter = TokenBucket(10, 1.0)

async def rate_limited_request(url):
    await limiter.acquire()
    return await fetch_url(url)
```

## 6. Circuit Breaker Pattern

```python
from enum import Enum
import time

class State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class CircuitBreaker:
    def __init__(
        self,
        failure_threshold=5,
        recovery_timeout=60,
        expected_exception=Exception
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception

        self.failure_count = 0
        self.last_failure_time = None
        self.state = State.CLOSED

    async def call(self, coro):
        if self.state == State.OPEN:
            if self._should_attempt_reset():
                self.state = State.HALF_OPEN
            else:
                raise Exception("Circuit breaker is OPEN")

        try:
            result = await coro()
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise

    def _should_attempt_reset(self):
        return (
            self.last_failure_time is not None and
            time.time() - self.last_failure_time >=
            self.recovery_timeout
        )

    def _on_success(self):
        self.failure_count = 0
        self.state = State.CLOSED

    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            self.state = State.OPEN

# Usage
breaker = CircuitBreaker(failure_threshold=3)

async def protected_call():
    return await breaker.call(
        lambda: unstable_service()
    )
```

## 7. Caching Pattern

```python
from functools import wraps
import time

def async_lru_cache(maxsize=128, ttl=None):
    cache = {}
    timestamps = {}

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            key = str(args) + str(kwargs)

            # Check if cached and not expired
            if key in cache:
                if ttl is None:
                    return cache[key]

                age = time.time() - timestamps[key]
                if age < ttl:
                    return cache[key]

            # Compute and cache result
            result = await func(*args, **kwargs)

            cache[key] = result
            timestamps[key] = time.time()

            # Evict oldest if over maxsize
            if len(cache) > maxsize:
                oldest_key = min(
                    timestamps,
                    key=timestamps.get
                )
                del cache[oldest_key]
                del timestamps[oldest_key]

            return result

        return wrapper
    return decorator

# Usage
@async_lru_cache(maxsize=100, ttl=300)
async def fetch_user_data(user_id):
    return await expensive_api_call(user_id)
```

## 8. Graceful Shutdown Pattern

```python
import signal

class Application:
    def __init__(self):
        self.should_exit = False
        self.tasks = []

    async def startup(self):
        # Setup signal handlers
        loop = asyncio.get_event_loop()

        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(
                sig,
                lambda: asyncio.create_task(
                    self.shutdown()
                )
            )

    async def shutdown(self):
        print("Shutting down...")
        self.should_exit = True

        # Cancel all tasks
        for task in self.tasks:
            task.cancel()

        # Wait for tasks to complete
        await asyncio.gather(
            *self.tasks,
            return_exceptions=True
        )

        print("Shutdown complete")

    async def run(self):
        await self.startup()

        # Run main application logic
        self.tasks.append(
            asyncio.create_task(self.worker())
        )

        await asyncio.gather(*self.tasks)

    async def worker(self):
        while not self.should_exit:
            await asyncio.sleep(1)
            # Do work

# Usage
app = Application()
asyncio.run(app.run())
```

## 9. Fan-Out/Fan-In Pattern

```python
async def fan_out_fan_in(items, worker_count):
    # Create queues
    input_queue = asyncio.Queue()
    output_queue = asyncio.Queue()

    # Start workers
    workers = [
        asyncio.create_task(
            worker(input_queue, output_queue)
        )
        for _ in range(worker_count)
    ]

    # Fan-out: distribute work
    for item in items:
        await input_queue.put(item)

    # Signal workers to stop
    for _ in range(worker_count):
        await input_queue.put(None)

    # Wait for workers to finish
    await asyncio.gather(*workers)

    # Fan-in: collect results
    results = []
    while not output_queue.empty():
        results.append(await output_queue.get())

    return results

async def worker(input_queue, output_queue):
    while True:
        item = await input_queue.get()

        if item is None:
            break

        result = await process(item)
        await output_queue.put(result)
```

## 10. Batch Processing Pattern

```python
async def batch_processor(
    items,
    batch_size=100,
    max_concurrent_batches=5
):
    semaphore = asyncio.Semaphore(max_concurrent_batches)

    async def process_batch(batch):
        async with semaphore:
            return await process_batch_items(batch)

    # Split into batches
    batches = [
        items[i:i + batch_size]
        for i in range(0, len(items), batch_size)
    ]

    # Process batches concurrently
    results = await asyncio.gather(
        *[process_batch(batch) for batch in batches]
    )

    # Flatten results
    return [item for batch in results for item in batch]
```

## Best Practices Summary

1. **Use connection pools** for database and API clients
2. **Implement retries** with exponential backoff
3. **Add rate limiting** to avoid overwhelming services
4. **Use circuit breakers** for external dependencies
5. **Cache expensive operations** with TTL
6. **Handle shutdown gracefully** with signal handlers
7. **Batch operations** when possible for efficiency
8. **Limit concurrency** with semaphores
9. **Monitor and log** all async operations
10. **Test thoroughly** including error cases
