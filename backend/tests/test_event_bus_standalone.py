"""
Standalone Event Bus Test (avoids infrastructure/__init__.py import issues)
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


async def main():
    """Run event bus tests"""
    # Import directly to avoid __init__.py
    import importlib.util

    # Load event_bus module directly
    spec = importlib.util.spec_from_file_location(
        "event_bus",
        "app/infrastructure/event_bus.py"
    )
    event_bus_module = importlib.util.module_from_spec(spec)

    # Mock logger to avoid config issues
    import logging
    logging.basicConfig(level=logging.INFO)

    # Execute the module
    spec.loader.exec_module(event_bus_module)

    MemoryEventBus = event_bus_module.MemoryEventBus

    # Create event bus
    bus = MemoryEventBus()
    received = []

    async def handler(event_type, **kwargs):
        received.append({'type': event_type, 'data': kwargs})
        print(f'  Received: {event_type}, data: {kwargs}')

    # Test 1: Subscribe and publish
    print('Test 1: Subscribe and publish')
    await bus.subscribe('test.event', handler)
    await bus.publish('test.event', message='Hello World')
    assert len(received) == 1, f"Expected 1, got {len(received)}"

    # Test 2: Wildcard subscription
    print('Test 2: Wildcard subscription')
    await bus.subscribe_wildcard('user.*', handler)
    await bus.publish('user.created', user_id='123')
    await bus.publish('user.updated', user_id='456')
    assert len(received) == 3, f"Expected 3, got {len(received)}"

    # Test 3: Get subscribers count
    print('Test 3: Get subscribers count')
    count = bus.get_subscribers_count('test.event')
    print(f'  Subscribers for test.event: {count}')
    assert count == 1, f"Expected 1, got {count}"

    count2 = bus.get_subscribers_count('user.created')
    print(f'  Subscribers for user.created: {count2}')
    assert count2 == 1, f"Expected 1, got {count2}"

    # Test 4: Unsubscribe
    print('Test 4: Unsubscribe')
    await bus.unsubscribe('test.event', handler)
    count3 = bus.get_subscribers_count('test.event')
    print(f'  Subscribers after unsubscribe: {count3}')
    assert count3 == 0, f"Expected 0, got {count3}"

    # Test 5: Clear all
    print('Test 5: Clear all')
    await bus.clear()
    count4 = bus.get_subscribers_count('user.created')
    print(f'  Subscribers after clear: {count4}')
    assert count4 == 0, f"Expected 0, got {count4}"

    # Test 6: Multiple subscribers
    print('Test 6: Multiple subscribers')
    results = {"h1": 0, "h2": 0}

    async def h1(event_type, **kwargs):
        results["h1"] += 1

    async def h2(event_type, **kwargs):
        results["h2"] += 1

    await bus.subscribe('multi.test', h1)
    await bus.subscribe('multi.test', h2)
    await bus.publish('multi.test')
    assert results["h1"] == 1 and results["h2"] == 1

    # Test 7: Wildcard unsubscribe
    print('Test 7: Wildcard unsubscribe')
    await bus.subscribe_wildcard('order.*', handler)
    count5 = bus.get_subscribers_count('order.created')
    print(f'  Subscribers for order.created: {count5}')
    assert count5 == 1

    await bus.unsubscribe_wildcard('order.*', handler)
    count6 = bus.get_subscribers_count('order.created')
    print(f'  Subscribers after unsubscribe_wildcard: {count6}')
    assert count6 == 0

    await bus.close()
    print()
    print('✅ All tests passed!')


if __name__ == '__main__':
    asyncio.run(main())
