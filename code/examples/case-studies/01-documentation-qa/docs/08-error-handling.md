# Error Handling in Asyncio

## Overview

Proper error handling is crucial in asyncio applications
to prevent silent failures, resource leaks, and
unexpected behavior.

## Exception Basics

Exceptions in async code work similarly to synchronous
code but require special attention when dealing with
concurrent tasks.

### Try-Except in Coroutines

```python
async def safe_operation():
    try:
        result = await risky_operation()
        return result
    except ValueError as e:
        print(f"Value error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise
```

## Task Exceptions

### Checking Task Results

```python
async def main():
    task = asyncio.create_task(failing_coroutine())

    # Wait for task
    await task  # Exception raised here

    # Or check if done
    if task.done():
        try:
            result = task.result()
        except Exception as e:
            print(f"Task failed: {e}")
```

### Exceptions in gather()

```python
# Default: first exception cancels other tasks
try:
    results = await asyncio.gather(
        task1(),
        task2(),
        task3()
    )
except Exception as e:
    print(f"A task failed: {e}")

# Alternative: collect all exceptions
results = await asyncio.gather(
    task1(),
    task2(),
    task3(),
    return_exceptions=True
)

for result in results:
    if isinstance(result, Exception):
        print(f"Error: {result}")
    else:
        print(f"Success: {result}")
```

## CancelledError

Special exception raised when a task is cancelled.

### Handling Cancellation

```python
async def cancellable_task():
    try:
        while True:
            await asyncio.sleep(1)
            print("Working...")
    except asyncio.CancelledError:
        print("Task was cancelled")
        # Cleanup code here
        raise  # Re-raise to complete cancellation
```

### Shielding from Cancellation

```python
async def important_work():
    try:
        # This part can be cancelled
        await setup()

        # This part cannot be cancelled
        await asyncio.shield(critical_operation())

        # This part can be cancelled again
        await cleanup()
    except asyncio.CancelledError:
        print("Cancelled, but critical operation completed")
        raise
```

## Timeout Errors

### Using wait_for()

```python
async def timed_operation():
    try:
        result = await asyncio.wait_for(
            slow_operation(),
            timeout=5.0
        )
        return result
    except asyncio.TimeoutError:
        print("Operation timed out")
        return None
```

### Python 3.11+ timeout()

```python
async def timed_operation():
    try:
        async with asyncio.timeout(5.0):
            result = await slow_operation()
            return result
    except asyncio.TimeoutError:
        print("Operation timed out")
        return None
```

## Exception Groups (Python 3.11+)

Handle multiple exceptions from task groups:

```python
async def main():
    async with asyncio.TaskGroup() as tg:
        tg.create_task(task1())
        tg.create_task(task2())
        tg.create_task(task3())
    # If any task fails, ExceptionGroup is raised

try:
    await main()
except* ValueError as eg:
    print(f"ValueErrors: {eg.exceptions}")
except* TypeError as eg:
    print(f"TypeErrors: {eg.exceptions}")
```

## Unhandled Exceptions

### Exception Handler for Event Loop

```python
def exception_handler(loop, context):
    exception = context.get('exception')
    message = context.get('message')

    print(f"Caught exception: {exception}")
    print(f"Message: {message}")

    # Optionally stop the loop
    # loop.stop()

loop = asyncio.get_event_loop()
loop.set_exception_handler(exception_handler)
```

### Default Exception Handler

```python
# Restore default handler
loop.set_exception_handler(None)
```

## Common Error Patterns

### Retry Logic

```python
async def retry(
    coro,
    max_attempts=3,
    delay=1.0,
    backoff=2.0
):
    for attempt in range(max_attempts):
        try:
            return await coro
        except Exception as e:
            if attempt == max_attempts - 1:
                raise

            wait_time = delay * (backoff ** attempt)
            print(f"Attempt {attempt + 1} failed, "
                  f"retrying in {wait_time}s")
            await asyncio.sleep(wait_time)

# Usage
result = await retry(unstable_operation())
```

### Circuit Breaker

```python
class CircuitBreaker:
    def __init__(
        self,
        failure_threshold=5,
        timeout=60
    ):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.last_failure_time = None
        self.state = 'closed'  # closed, open, half-open

    async def call(self, coro):
        if self.state == 'open':
            if (time.time() - self.last_failure_time >
                self.timeout):
                self.state = 'half-open'
            else:
                raise Exception("Circuit breaker is open")

        try:
            result = await coro
            self.on_success()
            return result
        except Exception as e:
            self.on_failure()
            raise

    def on_success(self):
        self.failures = 0
        self.state = 'closed'

    def on_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()

        if self.failures >= self.failure_threshold:
            self.state = 'open'
```

### Timeout with Fallback

```python
async def with_fallback(primary, fallback, timeout=5.0):
    try:
        return await asyncio.wait_for(
            primary(),
            timeout=timeout
        )
    except (asyncio.TimeoutError, Exception) as e:
        print(f"Primary failed: {e}, using fallback")
        return await fallback()
```

## Resource Cleanup

### Using Finally

```python
async def safe_resource_usage():
    resource = None
    try:
        resource = await acquire_resource()
        await use_resource(resource)
    except Exception as e:
        print(f"Error: {e}")
        raise
    finally:
        if resource:
            await release_resource(resource)
```

### Async Context Managers

```python
class AsyncResource:
    async def __aenter__(self):
        self.resource = await acquire_resource()
        return self.resource

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await release_resource(self.resource)
        return False  # Don't suppress exceptions

async def use_resource():
    async with AsyncResource() as resource:
        await work_with(resource)
    # Resource automatically cleaned up
```

## Debugging Tips

### Enable Debug Mode

```python
import asyncio

asyncio.run(main(), debug=True)
```

Debug mode shows:
- Slow callbacks (> 100ms)
- Tasks destroyed without being awaited
- Detailed exception tracebacks

### Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)

async def logged_operation():
    try:
        await risky_operation()
    except Exception:
        logging.exception("Operation failed")
        raise
```

## Best Practices

- Always handle or propagate exceptions
- Use `return_exceptions=True` with gather() when
  appropriate
- Re-raise CancelledError after cleanup
- Set timeouts for all I/O operations
- Use circuit breakers for external services
- Implement retry logic with exponential backoff
- Clean up resources in finally blocks
- Use async context managers for resource management
- Log exceptions with full context
- Enable debug mode during development
- Set custom exception handlers for production
- Test error paths thoroughly
- Monitor and alert on unhandled exceptions
