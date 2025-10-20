# The Event Loop

## What is the Event Loop?

The event loop is the core of asyncio. It manages and
executes all asynchronous operations, handling task
scheduling, I/O events, and callbacks.

## How It Works

The event loop:
1. Checks for completed I/O operations
2. Runs callbacks and scheduled tasks
3. Switches between suspended coroutines
4. Repeats until no more work remains

## Starting the Event Loop

### Python 3.7+

Use `asyncio.run()` (recommended):

```python
import asyncio

async def main():
    await asyncio.sleep(1)
    print("Done")

asyncio.run(main())
```

### Python 3.6 and Earlier

Manual event loop management:

```python
loop = asyncio.get_event_loop()
try:
    loop.run_until_complete(main())
finally:
    loop.close()
```

## Getting the Current Loop

Inside a running coroutine:

```python
async def my_coroutine():
    loop = asyncio.get_event_loop()
    # Or in Python 3.7+
    loop = asyncio.get_running_loop()
```

Note: `get_running_loop()` raises an error if no loop
is running, making it safer for detecting mistakes.

## Running Multiple Coroutines

### Sequential Execution

```python
async def main():
    await task1()
    await task2()
    # Takes time1 + time2
```

### Concurrent Execution

```python
async def main():
    await asyncio.gather(task1(), task2())
    # Takes max(time1, time2)
```

## Scheduling Callbacks

### Call Soon

```python
def callback():
    print("Callback executed")

loop = asyncio.get_running_loop()
loop.call_soon(callback)
```

### Call Later

```python
loop.call_later(5, callback)  # Run after 5 seconds
```

### Call At

```python
when = loop.time() + 10
loop.call_at(when, callback)  # Run at specific time
```

## Event Loop Policies

Event loop policies control how event loops are created
and managed:

```python
# Get current policy
policy = asyncio.get_event_loop_policy()

# Set custom policy
asyncio.set_event_loop_policy(custom_policy)
```

## Running Blocking Code

Never run blocking code directly in the event loop. Use
`run_in_executor()` instead:

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def main():
    loop = asyncio.get_running_loop()

    # Run blocking function in thread pool
    result = await loop.run_in_executor(
        None,  # Use default executor
        blocking_function,
        arg1,
        arg2
    )
```

## Event Loop Methods

Key methods:

- `run_until_complete(coro)`: Run until coroutine done
- `run_forever()`: Run until stop() is called
- `stop()`: Stop the loop
- `close()`: Close the loop (cannot be restarted)
- `is_running()`: Check if loop is running
- `is_closed()`: Check if loop is closed

## Debug Mode

Enable debug mode for development:

```python
asyncio.run(main(), debug=True)
```

Or:

```python
loop = asyncio.get_event_loop()
loop.set_debug(True)
```

Debug mode enables:
- Detailed logging of coroutine execution
- Warnings for slow callbacks
- Detection of unawaited coroutines

## Multiple Event Loops

Generally avoid multiple event loops in one thread, but
you can have one loop per thread:

```python
import threading

def run_in_thread(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(coro)
    finally:
        loop.close()

thread = threading.Thread(
    target=run_in_thread,
    args=(my_coroutine(),)
)
thread.start()
```

## Best Practices

- Use `asyncio.run()` for simple programs
- Enable debug mode during development
- Avoid blocking operations in the event loop
- Use one event loop per thread
- Clean up resources before closing the loop
- Handle KeyboardInterrupt gracefully
