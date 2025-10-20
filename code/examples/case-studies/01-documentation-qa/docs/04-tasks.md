# Tasks and Concurrent Execution

## What are Tasks?

A Task is a wrapper around a coroutine that schedules
it for execution on the event loop. Tasks allow
coroutines to run concurrently with other tasks.

## Creating Tasks

### Python 3.7+

Use `asyncio.create_task()`:

```python
async def fetch_data(url):
    await asyncio.sleep(1)
    return f"Data from {url}"

async def main():
    task = asyncio.create_task(fetch_data("example.com"))
    # Task is now running in the background
    result = await task
```

### Python 3.6

Use `asyncio.ensure_future()`:

```python
task = asyncio.ensure_future(fetch_data("example.com"))
```

## Running Tasks Concurrently

### Multiple Independent Tasks

```python
async def main():
    task1 = asyncio.create_task(fetch_data("site1.com"))
    task2 = asyncio.create_task(fetch_data("site2.com"))
    task3 = asyncio.create_task(fetch_data("site3.com"))

    # All tasks run concurrently
    result1 = await task1
    result2 = await task2
    result3 = await task3
```

### Using gather()

`asyncio.gather()` runs awaitables concurrently and
returns results in order:

```python
async def main():
    results = await asyncio.gather(
        fetch_data("site1.com"),
        fetch_data("site2.com"),
        fetch_data("site3.com")
    )
    # results = ["Data from site1.com", ...]
```

### gather() with Error Handling

```python
results = await asyncio.gather(
    task1(),
    task2(),
    task3(),
    return_exceptions=True  # Return exceptions instead
)                           # of raising

for result in results:
    if isinstance(result, Exception):
        print(f"Error: {result}")
    else:
        print(f"Success: {result}")
```

## Task States

Tasks can be in several states:

- **Pending**: Not yet executed
- **Running**: Currently executing
- **Done**: Completed (with result or exception)
- **Cancelled**: Cancelled before completion

Check task state:

```python
if task.done():
    result = task.result()
elif task.cancelled():
    print("Task was cancelled")
```

## Cancelling Tasks

Cancel a running task:

```python
async def main():
    task = asyncio.create_task(long_operation())
    await asyncio.sleep(1)

    task.cancel()  # Request cancellation

    try:
        await task
    except asyncio.CancelledError:
        print("Task was cancelled")
```

Handle cancellation in the task:

```python
async def long_operation():
    try:
        while True:
            await asyncio.sleep(1)
            print("Working...")
    except asyncio.CancelledError:
        print("Cleaning up...")
        raise  # Re-raise to complete cancellation
```

## Task Timeouts

### Using wait_for()

```python
async def main():
    try:
        result = await asyncio.wait_for(
            slow_operation(),
            timeout=5.0
        )
    except asyncio.TimeoutError:
        print("Operation timed out")
```

### Manual Timeout

```python
async def main():
    task = asyncio.create_task(slow_operation())

    try:
        result = await asyncio.wait_for(task, timeout=5.0)
    except asyncio.TimeoutError:
        task.cancel()
        print("Cancelled due to timeout")
```

## Waiting for Multiple Tasks

### wait() Function

More control than `gather()`:

```python
done, pending = await asyncio.wait(
    [task1, task2, task3],
    return_when=asyncio.FIRST_COMPLETED
)
```

Return conditions:
- `FIRST_COMPLETED`: Return when any task completes
- `FIRST_EXCEPTION`: Return when any task raises
- `ALL_COMPLETED`: Return when all tasks complete

### as_completed()

Process results as they complete:

```python
for coro in asyncio.as_completed([task1, task2, task3]):
    result = await coro
    print(f"Got result: {result}")
```

## Task Names

Name tasks for easier debugging:

```python
task = asyncio.create_task(
    fetch_data("example.com"),
    name="fetch-example"
)

print(task.get_name())  # "fetch-example"
```

## Getting All Tasks

Retrieve all running tasks:

```python
tasks = asyncio.all_tasks()

for task in tasks:
    print(f"Task: {task.get_name()}")
```

Get current task:

```python
current = asyncio.current_task()
```

## Task Callbacks

Add callbacks to run when task completes:

```python
def callback(task):
    try:
        result = task.result()
        print(f"Task completed: {result}")
    except Exception as e:
        print(f"Task failed: {e}")

task = asyncio.create_task(fetch_data("example.com"))
task.add_done_callback(callback)
```

## Best Practices

- Name tasks for better debugging
- Always await or cancel created tasks
- Handle CancelledError appropriately
- Use gather() for simple concurrent execution
- Use wait() when you need fine-grained control
- Set reasonable timeouts for operations
- Clean up resources in cancellation handlers
- Avoid creating too many concurrent tasks
