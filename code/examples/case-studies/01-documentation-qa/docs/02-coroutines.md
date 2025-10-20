# Coroutines in Asyncio

## What are Coroutines?

A coroutine is a function defined with `async def` that
can pause execution at specific points and resume later.
Coroutines are the building blocks of asyncio programs.

## Defining Coroutines

```python
async def fetch_data():
    # This is a coroutine
    await asyncio.sleep(1)
    return "data"
```

Key points:
- Use `async def` to define a coroutine
- Use `await` to pause and wait for another coroutine
- Can only use `await` inside an `async def` function

## Running Coroutines

You cannot call a coroutine like a regular function:

```python
# WRONG - This creates a coroutine object but doesn't
# run it
result = fetch_data()

# CORRECT - Use asyncio.run() to execute
result = asyncio.run(fetch_data())
```

## The await Keyword

The `await` keyword:
- Suspends coroutine execution
- Yields control back to the event loop
- Resumes when the awaited operation completes

```python
async def main():
    result = await fetch_data()  # Pauses here
    print(result)  # Resumes here when data is ready
```

## Coroutine Chaining

Coroutines can await other coroutines:

```python
async def fetch_user(user_id):
    await asyncio.sleep(1)
    return f"User {user_id}"

async def fetch_user_posts(user_id):
    user = await fetch_user(user_id)
    await asyncio.sleep(1)
    return f"Posts for {user}"

async def main():
    posts = await fetch_user_posts(123)
    print(posts)
```

## Async Context Managers

Use `async with` for resources requiring async setup
and cleanup:

```python
async def main():
    async with aiohttp.ClientSession() as session:
        async with session.get('http://example.com') as r:
            html = await r.text()
```

## Async Iterators

Use `async for` to iterate over async iterables:

```python
async def generate_numbers():
    for i in range(10):
        await asyncio.sleep(0.1)
        yield i

async def main():
    async for num in generate_numbers():
        print(num)
```

## Common Mistakes

1. **Forgetting await**:
   ```python
   # WRONG
   data = fetch_data()

   # CORRECT
   data = await fetch_data()
   ```

2. **Using await outside async def**:
   ```python
   # WRONG
   def regular_function():
       await fetch_data()

   # CORRECT
   async def async_function():
       await fetch_data()
   ```

3. **Not running the coroutine**:
   ```python
   # WRONG
   fetch_data()

   # CORRECT
   asyncio.run(fetch_data())
   ```

## Coroutine Lifecycle

1. Created when called (doesn't run yet)
2. Scheduled on event loop
3. Executed until first `await`
4. Suspended while awaiting
5. Resumed when awaited task completes
6. Continues until completion or exception

## Best Practices

- Always `await` coroutines or schedule them as tasks
- Use descriptive names for async functions
- Handle exceptions within coroutines
- Avoid blocking operations inside coroutines
- Use `asyncio.create_task()` for concurrent execution
