# Testing Asyncio Code

## Overview

Testing asynchronous code requires special tools and
techniques. This guide covers best practices for
testing asyncio applications.

## Basic Test Setup

### Using pytest-asyncio

Install the plugin:

```bash
pip install pytest-asyncio
```

Write async tests:

```python
import pytest
import asyncio

@pytest.mark.asyncio
async def test_async_function():
    result = await async_operation()
    assert result == expected_value
```

### Using unittest

```python
import unittest
import asyncio

class TestAsyncCode(unittest.TestCase):
    def test_async_function(self):
        async def run_test():
            result = await async_operation()
            self.assertEqual(result, expected_value)

        asyncio.run(run_test())
```

## Testing Patterns

### Testing Coroutines

```python
@pytest.mark.asyncio
async def test_coroutine():
    result = await my_coroutine("input")
    assert result == "expected output"
```

### Testing with Fixtures

```python
@pytest.fixture
async def async_client():
    client = await create_client()
    yield client
    await client.close()

@pytest.mark.asyncio
async def test_with_client(async_client):
    result = await async_client.fetch_data()
    assert result is not None
```

### Testing Concurrent Operations

```python
@pytest.mark.asyncio
async def test_concurrent_tasks():
    results = await asyncio.gather(
        task1(),
        task2(),
        task3()
    )

    assert len(results) == 3
    assert all(r is not None for r in results)
```

## Mocking Async Functions

### Using unittest.mock

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_with_mock():
    mock_client = AsyncMock()
    mock_client.fetch_data.return_value = "mocked data"

    result = await mock_client.fetch_data()
    assert result == "mocked data"
    mock_client.fetch_data.assert_called_once()
```

### Patching Async Functions

```python
@pytest.mark.asyncio
@patch('module.async_function', new_callable=AsyncMock)
async def test_with_patch(mock_func):
    mock_func.return_value = "mocked"

    result = await function_that_calls_async_function()

    assert result == "mocked"
    mock_func.assert_called()
```

## Testing Error Handling

### Testing Exceptions

```python
@pytest.mark.asyncio
async def test_exception_handling():
    with pytest.raises(ValueError):
        await function_that_raises()
```

### Testing Timeouts

```python
@pytest.mark.asyncio
async def test_timeout():
    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(
            slow_operation(),
            timeout=0.1
        )
```

### Testing Cancellation

```python
@pytest.mark.asyncio
async def test_cancellation():
    task = asyncio.create_task(long_running_task())
    await asyncio.sleep(0.1)

    task.cancel()

    with pytest.raises(asyncio.CancelledError):
        await task
```

## Testing with Time Control

### Using asyncio.sleep Mock

```python
@pytest.mark.asyncio
@patch('asyncio.sleep', return_value=None)
async def test_with_mocked_sleep(mock_sleep):
    await function_with_sleep()
    mock_sleep.assert_called()
```

### Fast-Forward Time

```python
import time

@pytest.mark.asyncio
async def test_time_based_logic():
    start = time.time()

    # Use very small sleep values in tests
    await function_with_delays()

    duration = time.time() - start
    assert duration < 1.0  # Should be fast in tests
```

## Testing Streams

### Mock StreamReader/Writer

```python
@pytest.mark.asyncio
async def test_stream_handler():
    # Create mock streams
    reader = asyncio.StreamReader()
    writer_transport = AsyncMock()
    writer = asyncio.StreamWriter(
        writer_transport,
        None,
        None,
        None
    )

    # Feed data to reader
    reader.feed_data(b"test data\n")
    reader.feed_eof()

    # Test handler
    await stream_handler(reader, writer)

    # Verify writes
    writer_transport.write.assert_called()
```

## Testing Queues

```python
@pytest.mark.asyncio
async def test_queue_processing():
    queue = asyncio.Queue()

    # Add test data
    await queue.put("item1")
    await queue.put("item2")
    await queue.put(None)  # Sentinel

    results = []

    async def consumer():
        while True:
            item = await queue.get()
            if item is None:
                break
            results.append(item)
            queue.task_done()

    await consumer()
    await queue.join()

    assert results == ["item1", "item2"]
```

## Integration Testing

### Testing Full Server

```python
@pytest.mark.asyncio
async def test_server():
    # Start server
    server = await asyncio.start_server(
        handle_client,
        'localhost',
        0  # Random port
    )

    port = server.sockets[0].getsockname()[1]

    async with server:
        # Test client connection
        reader, writer = await asyncio.open_connection(
            'localhost',
            port
        )

        writer.write(b"test message\n")
        await writer.drain()

        response = await reader.readline()
        assert response == b"expected response\n"

        writer.close()
        await writer.wait_closed()
```

## Performance Testing

### Measuring Execution Time

```python
@pytest.mark.asyncio
async def test_performance():
    import time

    start = time.perf_counter()

    await function_to_test()

    duration = time.perf_counter() - start

    assert duration < 1.0  # Should complete in 1 second
```

### Concurrent Load Testing

```python
@pytest.mark.asyncio
async def test_concurrent_load():
    num_requests = 1000

    async def make_request(i):
        result = await api_call(f"request-{i}")
        return result

    results = await asyncio.gather(
        *[make_request(i) for i in range(num_requests)]
    )

    assert len(results) == num_requests
    assert all(r is not None for r in results)
```

## Best Practices

### Use Fixtures for Setup/Teardown

```python
@pytest.fixture
async def database():
    db = await create_database()
    await db.initialize()

    yield db

    await db.cleanup()
    await db.close()

@pytest.mark.asyncio
async def test_database_operations(database):
    result = await database.query("SELECT * FROM users")
    assert result is not None
```

### Isolate Tests

```python
@pytest.mark.asyncio
async def test_isolated():
    # Create fresh resources for each test
    queue = asyncio.Queue()
    # Test with fresh queue
```

### Use Timeouts

```python
@pytest.mark.asyncio
@pytest.mark.timeout(5)  # Fail if takes > 5 seconds
async def test_with_timeout():
    await operation()
```

## Common Testing Mistakes

### Not Using pytest.mark.asyncio

```python
# WRONG - test won't run properly
async def test_async():
    await operation()

# CORRECT
@pytest.mark.asyncio
async def test_async():
    await operation()
```

### Creating Event Loop Manually

```python
# WRONG - conflicts with pytest-asyncio
def test_manual_loop():
    loop = asyncio.new_event_loop()
    loop.run_until_complete(operation())

# CORRECT - let pytest-asyncio handle it
@pytest.mark.asyncio
async def test_proper():
    await operation()
```

### Not Cleaning Up Resources

```python
# WRONG - may leak resources
@pytest.mark.asyncio
async def test_no_cleanup():
    client = await create_client()
    await client.fetch()
    # Missing cleanup!

# CORRECT
@pytest.mark.asyncio
async def test_with_cleanup():
    client = await create_client()
    try:
        await client.fetch()
    finally:
        await client.close()
```

## Testing Tools Summary

- **pytest-asyncio**: Essential for async tests
- **unittest.mock.AsyncMock**: Mock async functions
- **pytest-timeout**: Prevent hanging tests
- **pytest-cov**: Code coverage for async code
- **aioresponses**: Mock aiohttp requests
- **fakeredis**: Mock Redis for testing

## Configuration Example

`pytest.ini`:

```ini
[pytest]
asyncio_mode = auto
timeout = 10
markers =
    asyncio: mark test as async
    slow: mark test as slow
```

Run tests:

```bash
# Run all async tests
pytest -v

# Run with coverage
pytest --cov=mypackage --cov-report=html

# Run only fast tests
pytest -m "not slow"
```
