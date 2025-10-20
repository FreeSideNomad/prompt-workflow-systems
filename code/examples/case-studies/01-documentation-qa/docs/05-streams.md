# Asyncio Streams

## Overview

Asyncio streams provide high-level async/await-ready
APIs for network I/O. They offer a simpler interface
than working with low-level protocols and transports.

## Stream Basics

Streams come in pairs:
- **StreamReader**: For reading data
- **StreamWriter**: For writing data

## Creating a TCP Server

```python
async def handle_client(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter
):
    # Get client address
    addr = writer.get_extra_info('peername')
    print(f"Connected: {addr}")

    # Read data
    data = await reader.read(100)
    message = data.decode()

    # Write response
    writer.write(f"Echo: {message}".encode())
    await writer.drain()  # Flush buffer

    # Close connection
    writer.close()
    await writer.wait_closed()

async def main():
    server = await asyncio.start_server(
        handle_client,
        'localhost',
        8888
    )

    async with server:
        await server.serve_forever()
```

## Creating a TCP Client

```python
async def tcp_client():
    reader, writer = await asyncio.open_connection(
        'localhost',
        8888
    )

    # Send data
    writer.write(b'Hello, server!')
    await writer.drain()

    # Receive response
    data = await reader.read(100)
    print(f"Received: {data.decode()}")

    # Close
    writer.close()
    await writer.wait_closed()
```

## Reading Strategies

### Read Fixed Amount

```python
# Read exactly 100 bytes
data = await reader.read(100)
```

### Read Until Separator

```python
# Read until newline
line = await reader.readline()

# Read until custom separator
data = await reader.readuntil(b'\r\n\r\n')
```

### Read Exactly N Bytes

```python
# Read exactly 1024 bytes or raise EOF
data = await reader.readexactly(1024)
```

## Writing Data

### Basic Write

```python
writer.write(b'Hello')
await writer.drain()  # Wait for data to be sent
```

### Write Multiple Lines

```python
writer.writelines([b'Line 1\n', b'Line 2\n'])
await writer.drain()
```

### Check if Can Write

```python
if writer.can_write_eof():
    writer.write_eof()
```

## Stream Flow Control

### Pausing and Resuming

```python
# Pause reading
reader.feed_eof()

# Resume reading
# (automatic when reading methods are called)
```

### Drain Buffer

Always call `drain()` after `write()` for large data:

```python
writer.write(large_data)
await writer.drain()  # Ensure buffer isn't full
```

## Unix Domain Sockets

### Server

```python
server = await asyncio.start_unix_server(
    handle_client,
    '/tmp/mysocket.sock'
)
```

### Client

```python
reader, writer = await asyncio.open_unix_connection(
    '/tmp/mysocket.sock'
)
```

## SSL/TLS Support

### Secure Server

```python
import ssl

ssl_context = ssl.create_default_context(
    ssl.Purpose.CLIENT_AUTH
)
ssl_context.load_cert_chain('cert.pem', 'key.pem')

server = await asyncio.start_server(
    handle_client,
    'localhost',
    8888,
    ssl=ssl_context
)
```

### Secure Client

```python
ssl_context = ssl.create_default_context(
    ssl.Purpose.SERVER_AUTH
)

reader, writer = await asyncio.open_connection(
    'localhost',
    8888,
    ssl=ssl_context
)
```

## Stream Patterns

### Echo Server

```python
async def echo_handler(reader, writer):
    while True:
        data = await reader.read(1024)
        if not data:
            break

        writer.write(data)
        await writer.drain()

    writer.close()
    await writer.wait_closed()
```

### Line-Based Protocol

```python
async def line_handler(reader, writer):
    while True:
        line = await reader.readline()
        if not line:
            break

        response = process_line(line.decode().strip())
        writer.write(f"{response}\n".encode())
        await writer.drain()
```

### Chunked Transfer

```python
async def send_file(writer, filepath):
    with open(filepath, 'rb') as f:
        while True:
            chunk = f.read(8192)
            if not chunk:
                break

            writer.write(chunk)
            await writer.drain()
```

## Error Handling

```python
async def safe_handler(reader, writer):
    try:
        data = await reader.read(1024)
        # Process data
        writer.write(response)
        await writer.drain()
    except asyncio.IncompleteReadError:
        print("Connection closed unexpectedly")
    except ConnectionResetError:
        print("Connection reset by peer")
    finally:
        writer.close()
        await writer.wait_closed()
```

## Best Practices

- Always call `drain()` after `write()`
- Use `wait_closed()` instead of `close()` alone
- Handle connection errors gracefully
- Set timeouts for read operations
- Close writers in finally blocks
- Use SSL for sensitive data
- Limit buffer sizes to prevent memory issues
- Consider using protocols for complex applications
