# Asyncio Best Practices

## Overview

This document provides comprehensive best practices
for writing maintainable, robust, and efficient
asyncio applications.

## Code Organization

### 1. Clear Async/Sync Boundaries

```python
# Good: clear separation
async def async_handler():
    data = await fetch_data()
    result = process_sync(data)
    await save_result(result)

def process_sync(data):
    # Pure synchronous processing
    return transformed_data

# Bad: mixing unclear
def unclear_function():
    # Is this sync or async?
    pass
```

### 2. Descriptive Function Names

```python
# Good
async def fetch_user_from_database(user_id):
    pass

async def send_email_notification(user, message):
    pass

# Less clear
async def get_user(id):
    pass

async def send(u, m):
    pass
```

### 3. Type Hints

```python
from typing import List, Optional
import asyncio

async def fetch_users(
    user_ids: List[int],
    timeout: float = 10.0
) -> List[Optional[dict]]:
    tasks = [
        fetch_user(uid, timeout)
        for uid in user_ids
    ]
    return await asyncio.gather(*tasks)
```

## Error Handling

### 1. Always Handle Exceptions

```python
# Good
async def safe_operation():
    try:
        result = await risky_operation()
        return result
    except SpecificError as e:
        logger.error(f"Operation failed: {e}")
        return None
    except Exception as e:
        logger.exception("Unexpected error")
        raise

# Bad: silent failures
async def unsafe_operation():
    try:
        return await risky_operation()
    except:
        pass  # Silent failure!
```

### 2. Clean Up Resources

```python
# Good: guaranteed cleanup
async def with_cleanup():
    resource = None
    try:
        resource = await acquire_resource()
        await use_resource(resource)
    finally:
        if resource:
            await resource.close()

# Better: use context managers
async def with_context_manager():
    async with acquire_resource() as resource:
        await use_resource(resource)
    # Automatic cleanup
```

### 3. Handle Cancellation

```python
async def cancellable_operation():
    try:
        await long_running_task()
    except asyncio.CancelledError:
        logger.info("Operation cancelled")
        await cleanup()
        raise  # Always re-raise CancelledError
```

## Resource Management

### 1. Use Context Managers

```python
class AsyncDatabaseConnection:
    async def __aenter__(self):
        self.conn = await connect_to_database()
        return self.conn

    async def __aexit__(self, exc_type, exc_val, tb):
        await self.conn.close()
        return False

async def query_database():
    async with AsyncDatabaseConnection() as conn:
        return await conn.execute(query)
```

### 2. Connection Pooling

```python
# Good: reuse connections
class ServiceClient:
    def __init__(self):
        self.pool = None

    async def initialize(self):
        self.pool = await create_connection_pool(
            min_size=10,
            max_size=50
        )

    async def close(self):
        await self.pool.close()

    async def request(self, data):
        async with self.pool.acquire() as conn:
            return await conn.send(data)

# Bad: new connection per request
async def request(data):
    conn = await create_connection()
    result = await conn.send(data)
    await conn.close()
    return result
```

### 3. Limit Concurrency

```python
class RateLimitedClient:
    def __init__(self, max_concurrent=10):
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def request(self, url):
        async with self.semaphore:
            return await self._make_request(url)

    async def _make_request(self, url):
        # Actual request logic
        pass
```

## Task Management

### 1. Name Your Tasks

```python
# Good: named tasks for debugging
task = asyncio.create_task(
    fetch_data(user_id),
    name=f"fetch-user-{user_id}"
)

# Check task name in logs/debugging
logger.info(f"Task {task.get_name()} started")
```

### 2. Track Background Tasks

```python
class Application:
    def __init__(self):
        self.background_tasks = set()

    def create_task(self, coro, name=None):
        task = asyncio.create_task(coro, name=name)
        self.background_tasks.add(task)
        task.add_done_callback(
            self.background_tasks.discard
        )
        return task

    async def shutdown(self):
        for task in self.background_tasks:
            task.cancel()

        await asyncio.gather(
            *self.background_tasks,
            return_exceptions=True
        )
```

### 3. Set Timeouts

```python
# Good: always set timeouts for external operations
async def fetch_with_timeout(url):
    try:
        async with asyncio.timeout(10.0):
            return await fetch_url(url)
    except asyncio.TimeoutError:
        logger.warning(f"Request to {url} timed out")
        return None

# Bad: no timeout
async def fetch_no_timeout(url):
    return await fetch_url(url)  # May hang forever
```

## Testing

### 1. Make Code Testable

```python
# Good: dependency injection
class UserService:
    def __init__(self, db_client):
        self.db = db_client

    async def get_user(self, user_id):
        return await self.db.fetch_user(user_id)

# In tests
async def test_get_user():
    mock_db = MockDatabase()
    service = UserService(mock_db)
    user = await service.get_user(123)
    assert user is not None

# Bad: hard-coded dependencies
class UserService:
    async def get_user(self, user_id):
        # Hard to test!
        db = await connect_to_production_db()
        return await db.fetch_user(user_id)
```

### 2. Test Error Paths

```python
@pytest.mark.asyncio
async def test_handles_network_error():
    client = APIClient()

    with patch.object(
        client,
        '_make_request',
        side_effect=aiohttp.ClientError()
    ):
        result = await client.fetch_data()
        assert result is None  # Graceful degradation
```

## Logging and Monitoring

### 1. Structured Logging

```python
import logging
import time

logger = logging.getLogger(__name__)

async def logged_operation(user_id):
    start = time.perf_counter()

    logger.info(
        "Starting operation",
        extra={
            "user_id": user_id,
            "operation": "fetch_data"
        }
    )

    try:
        result = await fetch_user_data(user_id)

        duration = time.perf_counter() - start
        logger.info(
            "Operation completed",
            extra={
                "user_id": user_id,
                "duration": duration,
                "status": "success"
            }
        )

        return result

    except Exception as e:
        duration = time.perf_counter() - start
        logger.error(
            "Operation failed",
            extra={
                "user_id": user_id,
                "duration": duration,
                "error": str(e),
                "status": "error"
            }
        )
        raise
```

### 2. Add Metrics

```python
from dataclasses import dataclass
from collections import defaultdict

@dataclass
class Metrics:
    request_count: int = 0
    error_count: int = 0
    total_duration: float = 0.0

class MetricsCollector:
    def __init__(self):
        self.metrics = defaultdict(Metrics)

    def record_request(self, name, duration, success=True):
        m = self.metrics[name]
        m.request_count += 1
        m.total_duration += duration

        if not success:
            m.error_count += 1

    def get_stats(self, name):
        m = self.metrics[name]
        avg_duration = (
            m.total_duration / m.request_count
            if m.request_count > 0
            else 0
        )

        return {
            "requests": m.request_count,
            "errors": m.error_count,
            "avg_duration": avg_duration,
            "error_rate": (
                m.error_count / m.request_count
                if m.request_count > 0
                else 0
            )
        }
```

## Configuration

### 1. Use Environment Variables

```python
import os
from dataclasses import dataclass

@dataclass
class Config:
    database_url: str
    redis_url: str
    max_connections: int
    timeout: float

    @classmethod
    def from_env(cls):
        return cls(
            database_url=os.getenv(
                "DATABASE_URL",
                "postgresql://localhost/mydb"
            ),
            redis_url=os.getenv(
                "REDIS_URL",
                "redis://localhost"
            ),
            max_connections=int(
                os.getenv("MAX_CONNECTIONS", "10")
            ),
            timeout=float(os.getenv("TIMEOUT", "30.0"))
        )

config = Config.from_env()
```

### 2. Validate Configuration

```python
class Config:
    def __init__(self):
        self.timeout = float(os.getenv("TIMEOUT", "30.0"))
        self.max_retries = int(
            os.getenv("MAX_RETRIES", "3")
        )

        self.validate()

    def validate(self):
        if self.timeout <= 0:
            raise ValueError("Timeout must be positive")

        if self.max_retries < 0:
            raise ValueError(
                "Max retries cannot be negative"
            )
```

## Documentation

### 1. Document Async Functions

```python
async def fetch_user_data(
    user_id: int,
    timeout: float = 10.0
) -> Optional[dict]:
    """
    Fetch user data from the database.

    Args:
        user_id: The unique identifier for the user
        timeout: Maximum time to wait in seconds

    Returns:
        Dictionary containing user data, or None if
        not found or timeout occurs

    Raises:
        DatabaseError: If database connection fails
        ValueError: If user_id is invalid

    Example:
        user = await fetch_user_data(123)
        if user:
            print(user['name'])
    """
    pass
```

### 2. Document Patterns

```python
"""
Producer-Consumer Pattern Implementation

This module implements a multi-producer,
multi-consumer pattern using asyncio queues.

Usage:
    queue = asyncio.Queue(maxsize=100)

    # Start producers
    producers = [
        create_producer(queue, i)
        for i in range(3)
    ]

    # Start consumers
    consumers = [
        create_consumer(queue)
        for _ in range(5)
    ]

    await asyncio.gather(*producers, *consumers)
"""
```

## Common Mistakes to Avoid

### 1. Don't Mix Blocking and Async

```python
# BAD
async def bad_function():
    data = requests.get(url)  # Blocking!
    return data

# GOOD
async def good_function():
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()
```

### 2. Don't Forget to Await

```python
# BAD - creates coroutine but doesn't run it
async def bad():
    result = async_function()  # Missing await!
    return result

# GOOD
async def good():
    result = await async_function()
    return result
```

### 3. Don't Create Unbounded Concurrency

```python
# BAD - may create millions of tasks
tasks = [process(item) for item in huge_list]
await asyncio.gather(*tasks)

# GOOD - limit concurrency
semaphore = asyncio.Semaphore(100)

async def limited(item):
    async with semaphore:
        return await process(item)

results = await asyncio.gather(
    *[limited(item) for item in huge_list]
)
```

## Summary Checklist

- [ ] Use async/await consistently
- [ ] Handle all exceptions
- [ ] Clean up resources in finally blocks
- [ ] Set timeouts on I/O operations
- [ ] Limit concurrency appropriately
- [ ] Use connection pooling
- [ ] Name and track background tasks
- [ ] Add comprehensive logging
- [ ] Write tests including error cases
- [ ] Document async functions
- [ ] Use type hints
- [ ] Validate configuration
- [ ] Monitor performance
- [ ] Handle graceful shutdown
- [ ] Avoid blocking the event loop
