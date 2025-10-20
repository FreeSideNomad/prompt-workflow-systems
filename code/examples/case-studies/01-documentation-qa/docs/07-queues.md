# Asyncio Queues

## Overview

Asyncio queues provide a thread-safe way to distribute
work between producer and consumer coroutines. They
are essential for building robust concurrent systems.

## Queue Types

### FIFO Queue (Standard)

```python
queue = asyncio.Queue(maxsize=100)
```

Items are retrieved in first-in, first-out order.

### LIFO Queue (Stack)

```python
queue = asyncio.LifoQueue(maxsize=100)
```

Items are retrieved in last-in, first-out order (like
a stack).

### Priority Queue

```python
queue = asyncio.PriorityQueue(maxsize=100)
```

Items are retrieved by priority (lowest first).

```python
await queue.put((priority, data))
priority, data = await queue.get()
```

## Basic Operations

### Putting Items

```python
# Block if queue is full
await queue.put(item)

# Non-blocking, raises QueueFull if full
queue.put_nowait(item)
```

### Getting Items

```python
# Block if queue is empty
item = await queue.get()

# Non-blocking, raises QueueEmpty if empty
item = queue.get_nowait()
```

### Queue Status

```python
# Check if empty
if queue.empty():
    print("Queue is empty")

# Check if full
if queue.full():
    print("Queue is full")

# Get current size
size = queue.qsize()
```

## Producer-Consumer Pattern

```python
async def producer(queue, n):
    for i in range(n):
        await asyncio.sleep(0.1)
        await queue.put(i)
        print(f"Produced: {i}")

    # Signal completion
    await queue.put(None)

async def consumer(queue):
    while True:
        item = await queue.get()

        if item is None:
            queue.task_done()
            break

        print(f"Consumed: {item}")
        await asyncio.sleep(0.2)
        queue.task_done()

async def main():
    queue = asyncio.Queue()

    # Start producer and consumer
    await asyncio.gather(
        producer(queue, 10),
        consumer(queue)
    )
```

## Task Completion Tracking

### Using task_done() and join()

```python
async def worker(queue):
    while True:
        item = await queue.get()

        # Process item
        await process(item)

        # Mark as done
        queue.task_done()

async def main():
    queue = asyncio.Queue()

    # Start workers
    workers = [
        asyncio.create_task(worker(queue))
        for _ in range(3)
    ]

    # Add work items
    for i in range(10):
        await queue.put(i)

    # Wait for all items to be processed
    await queue.join()

    # Cancel workers
    for w in workers:
        w.cancel()
```

## Multiple Producers and Consumers

```python
async def main():
    queue = asyncio.Queue(maxsize=10)

    # Multiple producers
    producers = [
        asyncio.create_task(producer(queue, i))
        for i in range(3)
    ]

    # Multiple consumers
    consumers = [
        asyncio.create_task(consumer(queue))
        for _ in range(5)
    ]

    # Wait for production to complete
    await asyncio.gather(*producers)

    # Wait for queue to be empty
    await queue.join()

    # Clean up consumers
    for c in consumers:
        c.cancel()
```

## Priority Queue Example

```python
async def prioritized_tasks():
    queue = asyncio.PriorityQueue()

    # Add tasks with priorities (lower = higher priority)
    await queue.put((1, "High priority"))
    await queue.put((5, "Low priority"))
    await queue.put((3, "Medium priority"))

    while not queue.empty():
        priority, task = await queue.get()
        print(f"Processing: {task} (priority {priority})")
        queue.task_done()
```

## Bounded Queues

Use bounded queues to prevent memory issues:

```python
# Max 100 items
queue = asyncio.Queue(maxsize=100)

async def producer(queue):
    for i in range(1000):
        # Blocks when queue is full
        await queue.put(i)
        print(f"Produced {i}")
```

This provides backpressure: fast producers wait for
slow consumers.

## Queue Patterns

### Work Queue with Timeout

```python
async def timed_consumer(queue):
    while True:
        try:
            item = await asyncio.wait_for(
                queue.get(),
                timeout=5.0
            )
            await process(item)
            queue.task_done()
        except asyncio.TimeoutError:
            print("No work for 5 seconds, exiting")
            break
```

### Batching

```python
async def batch_consumer(queue, batch_size=10):
    while True:
        batch = []

        # Collect up to batch_size items
        for _ in range(batch_size):
            try:
                item = queue.get_nowait()
                batch.append(item)
            except asyncio.QueueEmpty:
                break

        if not batch:
            await asyncio.sleep(0.1)
            continue

        # Process batch
        await process_batch(batch)

        # Mark all as done
        for _ in batch:
            queue.task_done()
```

### Fan-Out Pattern

```python
async def fan_out(input_queue, output_queues):
    while True:
        item = await input_queue.get()

        # Send to all output queues
        for out_queue in output_queues:
            await out_queue.put(item)

        input_queue.task_done()
```

### Pipeline Pattern

```python
async def stage1(in_queue, out_queue):
    while True:
        item = await in_queue.get()
        result = await process_stage1(item)
        await out_queue.put(result)
        in_queue.task_done()

async def stage2(in_queue, out_queue):
    while True:
        item = await in_queue.get()
        result = await process_stage2(item)
        await out_queue.put(result)
        in_queue.task_done()

async def main():
    q1 = asyncio.Queue()
    q2 = asyncio.Queue()
    q3 = asyncio.Queue()

    await asyncio.gather(
        stage1(q1, q2),
        stage2(q2, q3),
        consumer(q3)
    )
```

## Error Handling

```python
async def safe_worker(queue):
    while True:
        try:
            item = await queue.get()

            try:
                await process(item)
            except Exception as e:
                print(f"Error processing {item}: {e}")
            finally:
                queue.task_done()

        except asyncio.CancelledError:
            # Clean shutdown
            break
```

## Best Practices

- Use bounded queues to prevent memory issues
- Always call `task_done()` after processing items
- Use `join()` to wait for queue processing to complete
- Handle exceptions within workers
- Cancel worker tasks cleanly
- Use priority queues for task prioritization
- Consider batching for efficiency
- Set appropriate queue sizes based on memory limits
- Monitor queue sizes in production
- Use timeouts to detect stalled consumers
