# AI Chunk Buffer Module

This module provides a pluggable interface for temporarily storing streaming AI text chunks before persistence.

## Architecture

The module is split into three components:

- **Application Layer** (`app.application.interfaces.chunk_buffer`): Interface `IAIChunkBuffer` defining the contract
- **Infrastructure Layer** (`app.infrastructure.ai_chunks`):
  - `redis_impl.py`: `RedisAIChunkBuffer` - Redis-based implementation (production-ready)
  - `memory_impl.py`: `MemoryAIChunkBuffer` - In-memory implementation (development/testing)

## Usage

### Using Redis Implementation (Recommended for Production)

```python
from app.infrastructure.ai_chunks import RedisAIChunkBuffer

# Create instance
buffer = RedisAIChunkBuffer()

# Use the buffer
await buffer.append_ai_chunk("msg_id_123", "Hello")
await buffer.append_ai_chunk("msg_id_123", " World")

content = await buffer.get_and_clear_ai_chunks("msg_id_123")
# Returns: "Hello World"

# Clean up
await buffer.close()
```

### Using Memory Implementation (Development/Testing)

```python
from app.infrastructure.ai_chunks import MemoryAIChunkBuffer

# Create instance
buffer = MemoryAIChunkBuffer()

# Use the buffer (same interface as Redis implementation)
await buffer.append_ai_chunk("msg_id_123", "Hello")
await buffer.append_ai_chunk("msg_id_123", " World")

content = await buffer.get_and_clear_ai_chunks("msg_id_123")
# Returns: "Hello World"

# Clean up
await buffer.close()
```

### Configuration-Based Selection

You can select the implementation based on configuration:

```python
from app.application.interfaces import IAIChunkBuffer
from app.infrastructure.ai_chunks import RedisAIChunkBuffer, MemoryAIChunkBuffer
from app.core.config import config

def create_chunk_buffer() -> IAIChunkBuffer:
    if config.ENVIRONMENT == "production":
        return RedisAIChunkBuffer()
    else:
        return MemoryAIChunkBuffer()

buffer = create_chunk_buffer()
```

## API Reference

### `IAIChunkBuffer` (Interface)

All implementations share the same interface:

- `async append_ai_chunk(ai_msg_id: str, content: str) -> None`
  - Append a text chunk to the buffer

- `async get_and_clear_ai_chunks(ai_msg_id: str) -> str`
  - Get all chunks and clear the buffer

- `async has_chunks(ai_msg_id: str) -> bool`
  - Check if chunks exist for a message

- `async get_chunks_without_clear(ai_msg_id: str) -> str`
  - Get chunks without clearing (for real-time visibility)

- `async close() -> None`
  - Close resources and cleanup

## Implementation Differences

### RedisAIChunkBuffer
- ✅ Persistent across restarts
- ✅ Supports distributed deployments
- ✅ Atomic operations (Lua scripts)
- ✅ Built-in TTL support
- ❌ Requires Redis dependency

### MemoryAIChunkBuffer
- ✅ No external dependencies
- ✅ Fast (in-memory)
- ❌ Data lost on restart
- ❌ Not suitable for multi-process deployments
- ❌ Manual cleanup required
