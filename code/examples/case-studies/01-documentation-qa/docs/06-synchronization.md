# Synchronization Primitives

## Overview

Asyncio provides synchronization primitives similar to
threading, but designed for coroutines. These help
coordinate access to shared resources and manage
concurrent execution.

## Lock

A lock ensures only one coroutine accesses a resource
at a time.

### Basic Usage

```python
import asyncio

lock = asyncio.Lock()

async def critical_section():
    async with lock:
        # Only one coroutine at a time
        await asyncio.sleep(1)
        print("Critical work done")
```

### Manual Lock Management

```python
async def manual_lock():
    await lock.acquire()
    try:
        # Critical section
        await do_work()
    finally:
        lock.release()
```

## Event

An event allows one or more coroutines to wait until
notified by another coroutine.

```python
event = asyncio.Event()

async def waiter():
    print("Waiting for event...")
    await event.wait()
    print("Event received!")

async def setter():
    await asyncio.sleep(2)
    event.set()
    print("Event set")

async def main():
    await asyncio.gather(waiter(), waiter(), setter())
```

### Event Methods

- `wait()`: Block until event is set
- `set()`: Set the event, wake all waiters
- `clear()`: Clear the event
- `is_set()`: Check if event is set

## Condition

A condition combines a lock with the ability to wait
for a notification.

```python
condition = asyncio.Condition()

async def consumer():
    async with condition:
        await condition.wait()
        # Consume resource
        print("Consumed")

async def producer():
    async with condition:
        # Produce resource
        print("Produced")
        condition.notify()
```

### Condition Methods

- `wait()`: Release lock and wait for notification
- `notify(n=1)`: Wake up n waiting coroutines
- `notify_all()`: Wake up all waiting coroutines

## Semaphore

A semaphore limits the number of concurrent accesses
to a resource.

```python
# Allow max 3 concurrent operations
semaphore = asyncio.Semaphore(3)

async def limited_resource():
    async with semaphore:
        # Max 3 coroutines here at once
        await asyncio.sleep(1)
        print("Access granted")

async def main():
    # Start 10 tasks but only 3 run concurrently
    await asyncio.gather(
        *[limited_resource() for _ in range(10)]
    )
```

### BoundedSemaphore

Raises an error if released more than acquired:

```python
sem = asyncio.BoundedSemaphore(3)

async with sem:
    # Work
    pass

# This would raise ValueError:
# sem.release()  # Released without acquiring
```

## Barrier

A barrier blocks until a specified number of
coroutines reach it.

```python
barrier = asyncio.Barrier(3)

async def synchronized_task(num):
    print(f"Task {num} working...")
    await asyncio.sleep(num)

    print(f"Task {num} waiting at barrier")
    await barrier.wait()

    print(f"Task {num} passed barrier")

async def main():
    await asyncio.gather(
        synchronized_task(1),
        synchronized_task(2),
        synchronized_task(3)
    )
```

## Queue

Queues are covered in detail in a separate document,
but are essential for producer-consumer patterns.

```python
queue = asyncio.Queue(maxsize=10)

async def producer():
    for i in range(5):
        await queue.put(i)
        print(f"Produced {i}")

async def consumer():
    while True:
        item = await queue.get()
        print(f"Consumed {item}")
        queue.task_done()
```

## Common Patterns

### Rate Limiting

```python
class RateLimiter:
    def __init__(self, rate: int, per: float):
        self.rate = rate
        self.per = per
        self.semaphore = asyncio.Semaphore(rate)

    async def acquire(self):
        await self.semaphore.acquire()
        asyncio.create_task(self._release_later())

    async def _release_later(self):
        await asyncio.sleep(self.per)
        self.semaphore.release()

# Use: 10 requests per second
limiter = RateLimiter(10, 1.0)

async def api_call():
    await limiter.acquire()
    # Make API call
```

### Resource Pool

```python
class ResourcePool:
    def __init__(self, size: int):
        self.resources = asyncio.Queue(maxsize=size)
        for i in range(size):
            self.resources.put_nowait(i)

    async def acquire(self):
        return await self.resources.get()

    async def release(self, resource):
        await self.resources.put(resource)

pool = ResourcePool(5)

async def use_resource():
    resource = await pool.acquire()
    try:
        # Use resource
        await asyncio.sleep(1)
    finally:
        await pool.release(resource)
```

### Periodic Task with Lock

```python
async def periodic_task():
    lock = asyncio.Lock()

    async def worker():
        while True:
            async with lock:
                # Ensure only one execution at a time
                await do_periodic_work()
            await asyncio.sleep(60)

    return asyncio.create_task(worker())
```

## Deadlock Prevention

### Use Timeouts

```python
async def safe_acquire():
    try:
        async with asyncio.timeout(5):
            async with lock:
                await work()
    except asyncio.TimeoutError:
        print("Could not acquire lock")
```

### Acquire in Order

Always acquire multiple locks in the same order:

```python
# Good: consistent order
async with lock_a:
    async with lock_b:
        # Work

# Bad: inconsistent order (may deadlock)
# Task 1: lock_a then lock_b
# Task 2: lock_b then lock_a
```

## Best Practices

- Use context managers (`async with`) for locks
- Set timeouts when acquiring locks
- Keep critical sections small
- Release locks in finally blocks if not using
  context managers
- Prefer higher-level primitives (Queue, Event)
  over manual lock management
- Use semaphores for rate limiting
- Document lock acquisition order
- Avoid holding locks across await points when
  possible
