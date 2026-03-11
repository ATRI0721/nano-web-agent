"""
Memory EventBus 单元测试
"""
import asyncio
import pytest
from app.infrastructure import MemoryEventBus


@pytest.mark.asyncio
async def test_subscribe_and_publish():
    """测试基本订阅和发布功能"""
    event_bus = MemoryEventBus()
    received_events = []

    async def handler(event_type: str, user_id: str, email: str):
        received_events.append({"event_type": event_type, "user_id": user_id, "email": email})

    await event_bus.subscribe("user.created", handler)
    await event_bus.publish("user.created", user_id="123", email="test@example.com")

    assert len(received_events) == 1
    assert received_events[0]["event_type"] == "user.created"
    assert received_events[0]["user_id"] == "123"
    assert received_events[0]["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_unsubscribe():
    """测试取消订阅功能"""
    event_bus = MemoryEventBus()
    received_events = []

    async def handler(event_type: str, **kwargs):
        received_events.append(kwargs)

    await event_bus.subscribe("user.created", handler)
    await event_bus.publish("user.created", user_id="123")
    assert len(received_events) == 1

    await event_bus.unsubscribe("user.created", handler)
    await event_bus.publish("user.created", user_id="456")
    assert len(received_events) == 1  # 没有新增


@pytest.mark.asyncio
async def test_multiple_subscribers():
    """测试多个订阅者接收同一事件"""
    event_bus = MemoryEventBus()
    results = {"handler1": 0, "handler2": 0, "handler3": 0}

    async def handler1(event_type: str, **kwargs):
        results["handler1"] += 1

    async def handler2(event_type: str, **kwargs):
        results["handler2"] += 1

    async def handler3(event_type: str, **kwargs):
        results["handler3"] += 1

    await event_bus.subscribe("test.event", handler1)
    await event_bus.subscribe("test.event", handler2)
    await event_bus.subscribe("test.event", handler3)

    await event_bus.publish("test.event")

    assert results["handler1"] == 1
    assert results["handler2"] == 1
    assert results["handler3"] == 1


@pytest.mark.asyncio
async def test_wildcard_subscription():
    """测试通配符订阅功能"""
    event_bus = MemoryEventBus()
    received_events = []

    async def wildcard_handler(event_type: str, **kwargs):
        received_events.append(event_type)

    await event_bus.subscribe_wildcard("user.*", wildcard_handler)

    await event_bus.publish("user.created", user_id="123")
    await event_bus.publish("user.updated", user_id="123")
    await event_bus.publish("user.deleted", user_id="123")
    await event_bus.publish("order.created", order_id="456")  # 不匹配

    assert len(received_events) == 3
    assert "user.created" in received_events
    assert "user.updated" in received_events
    assert "user.deleted" in received_events


@pytest.mark.asyncio
async def test_wildcard_unsubscribe():
    """测试取消通配符订阅"""
    event_bus = MemoryEventBus()
    received_events = []

    async def wildcard_handler(event_type: str, **kwargs):
        received_events.append(event_type)

    await event_bus.subscribe_wildcard("user.*", wildcard_handler)
    await event_bus.publish("user.created", user_id="123")
    assert len(received_events) == 1

    await event_bus.unsubscribe_wildcard("user.*", wildcard_handler)
    await event_bus.publish("user.updated", user_id="123")
    assert len(received_events) == 1  # 没有新增


@pytest.mark.asyncio
async def test_subscribers_count():
    """测试获取订阅者数量"""
    event_bus = MemoryEventBus()

    async def handler1(event_type: str, **kwargs):
        pass

    async def handler2(event_type: str, **kwargs):
        pass

    async def wildcard_handler(event_type: str, **kwargs):
        pass

    await event_bus.subscribe("user.created", handler1)
    await event_bus.subscribe("user.created", handler2)
    await event_bus.subscribe_wildcard("user.*", wildcard_handler)

    count = event_bus.get_subscribers_count("user.created")
    assert count == 3  # 2 个精确订阅 + 1 个通配符订阅


@pytest.mark.asyncio
async def test_clear_subscriptions():
    """测试清除所有订阅"""
    event_bus = MemoryEventBus()
    received_events = []

    async def handler(event_type: str, **kwargs):
        received_events.append(kwargs)

    await event_bus.subscribe("user.created", handler)
    await event_bus.subscribe_wildcard("*", handler)

    assert event_bus.get_subscribers_count("user.created") == 2

    await event_bus.clear()

    assert event_bus.get_subscribers_count("user.created") == 0
    await event_bus.publish("user.created", user_id="123")
    assert len(received_events) == 0


@pytest.mark.asyncio
async def test_handler_exception_handling():
    """测试处理器异常不影响其他处理器"""
    event_bus = MemoryEventBus()
    results = {"success": 0, "error": 0}

    async def error_handler(event_type: str, **kwargs):
        results["error"] += 1
        raise ValueError("Simulated error")

    async def success_handler(event_type: str, **kwargs):
        results["success"] += 1

    await event_bus.subscribe("test.event", error_handler)
    await event_bus.subscribe("test.event", success_handler)

    await event_bus.publish("test.event")

    assert results["error"] == 1
    assert results["success"] == 1  # 成功处理器仍然执行


@pytest.mark.asyncio
async def test_no_subscribers():
    """测试没有订阅者时发布事件不报错"""
    event_bus = MemoryEventBus()
    # 不应该抛出异常
    await event_bus.publish("nonexistent.event", data="test")


@pytest.mark.asyncio
async def test_complex_wildcard_patterns():
    """测试复杂的通配符模式"""
    event_bus = MemoryEventBus()
    received_events = []

    async def handler(event_type: str, **kwargs):
        received_events.append(event_type)

    # 订配 "order.*.paid"
    await event_bus.subscribe_wildcard("order.*.paid", handler)

    await event_bus.publish("order.123.paid")
    await event_bus.publish("order.456.paid")
    await event_bus.publish("order.123.created")  # 不匹配
    await event_bus.publish("order.paid")  # 不匹配

    assert len(received_events) == 2
    assert "order.123.paid" in received_events
    assert "order.456.paid" in received_events
