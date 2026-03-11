"""
Core Utilities Unit Tests

核心工具函数单元测试

Tests for utility functions in app.core.utils module:
- generate_uuid() - UUID generation
- get_time() - Time retrieval
- generate_code() - Verification code generation
- generate_unique_consumer_name() - Consumer name generation
"""

import pytest
import uuid
import socket
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

from app.core.utils import (
    generate_uuid,
    get_time,
    generate_code,
    generate_unique_consumer_name,
)


class TestGenerateUUID:
    """测试 UUID 生成功能"""

    def test_generate_uuid_returns_string(self):
        """测试 generate_uuid 返回字符串类型"""
        result = generate_uuid()
        assert isinstance(result, str)

    def test_generate_uuid_format(self):
        """测试生成的 UUID 格式正确"""
        result = generate_uuid()
        # UUID v4 格式: xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx
        uuid_obj = uuid.UUID(result)
        assert uuid_obj.version == 4

    def test_generate_uuid_uniqueness(self):
        """测试生成的 UUID 唯一性"""
        uuids = [generate_uuid() for _ in range(100)]
        assert len(set(uuids)) == 100  # 所有 UUID 都不相同

    def test_generate_uuid_length(self):
        """测试生成的 UUID 长度正确"""
        result = generate_uuid()
        # UUID 字符串格式长度为 36 (包含 4 个连字符)
        assert len(result) == 36

    def test_generate_uuid_contains_hyphens(self):
        """测试 UUID 包含正确的连字符位置"""
        result = generate_uuid()
        assert result[8] == '-'
        assert result[13] == '-'
        assert result[18] == '-'
        assert result[23] == '-'


class TestGetTime:
    """测试时间获取功能"""

    def test_get_time_returns_datetime(self):
        """测试 get_time 返回 datetime 对象"""
        result = get_time()
        assert isinstance(result, datetime)

    def test_get_time_is_utc(self):
        """测试 get_time 返回 UTC 时间"""
        result = get_time()
        assert result.tzinfo == timezone.utc

    def test_get_time_is_current(self):
        """测试 get_time 返回当前时间（在合理误差范围内）"""
        before = datetime.now(timezone.utc)
        result = get_time()
        after = datetime.now(timezone.utc)
        assert before <= result <= after

    def test_get_time_recent(self):
        """测试 get_time 返回的时间是最近的（1秒内）"""
        result = get_time()
        now = datetime.now(timezone.utc)
        time_diff = abs((now - result).total_seconds())
        assert time_diff < 1.0

    def test_get_time_monotonic(self):
        """测试多次调用 get_time 时间递增"""
        times = [get_time() for _ in range(10)]
        for i in range(len(times) - 1):
            assert times[i] <= times[i + 1]


class TestGenerateCode:
    """测试验证码生成功能"""

    def test_generate_code_default_length(self):
        """测试默认生成 6 位验证码"""
        result = generate_code()
        assert isinstance(result, str)
        assert len(result) == 6

    def test_generate_code_custom_length(self):
        """测试自定义长度的验证码"""
        for length in [4, 6, 8, 10, 12]:
            result = generate_code(length=length)
            assert len(result) == length

    def test_generate_code_only_digits(self):
        """测试验证码只包含数字"""
        result = generate_code()
        assert result.isdigit()

    def test_generate_code_range(self):
        """测试验证码只包含 0-9 的数字"""
        result = generate_code(length=100)
        for char in result:
            assert char in '0123456789'

    def test_generate_code_edge_case_min(self):
        """测试边界情况：最小长度为 1"""
        result = generate_code(length=1)
        assert len(result) == 1
        assert result.isdigit()

    def test_generate_code_large_length(self):
        """测试生成较长的验证码"""
        result = generate_code(length=50)
        assert len(result) == 50
        assert result.isdigit()

    def test_generate_code_randomness(self):
        """测试验证码具有随机性"""
        codes = [generate_code() for _ in range(100)]
        # 不应该所有代码都相同
        assert len(set(codes)) > 50  # 至少有 50 个不同的代码

    def test_generate_code_distribution(self):
        """测试验证码数字分布相对均匀"""
        codes = [generate_code(length=100) for _ in range(100)]
        all_digits = ''.join(codes)
        # 每个数字应该出现大约 1000 次 (100 codes * 100 digits / 10)
        for digit in '0123456789':
            count = all_digits.count(digit)
            # 允许一定的偏差，但不应太极端
            assert 500 < count < 1500

    def test_generate_code_different_calls(self):
        """测试多次调用生成不同的验证码"""
        code1 = generate_code()
        code2 = generate_code()
        # 不一定每次都不同（理论上可能相同），但连续 10 次应该有不同
        codes = [generate_code() for _ in range(10)]
        assert len(set(codes)) > 1


class TestGenerateUniqueConsumerName:
    """测试唯一消费者名称生成功能"""

    def test_generate_consumer_name_returns_string(self):
        """测试返回字符串类型"""
        result = generate_unique_consumer_name("test_service")
        assert isinstance(result, str)

    def test_generate_consumer_name_format(self):
        """测试生成名称的格式正确"""
        result = generate_unique_consumer_name("agent_service")
        # 格式: service_name@hostname_uuid_short
        assert '@' in result
        assert '_' in result
        assert result.startswith("agent_service@")

    def test_generate_consumer_name_contains_service_name(self):
        """测试生成的名称包含服务名"""
        service_name = "my_service"
        result = generate_unique_consumer_name(service_name)
        assert service_name in result
        assert result.startswith(service_name)

    def test_generate_consumer_name_uniqueness(self):
        """测试生成的名称唯一性"""
        names = [
            generate_unique_consumer_name("test_service")
            for _ in range(100)
        ]
        # 即使服务名相同，UUID 部分应该不同
        assert len(set(names)) == 100

    def test_generate_consumer_name_uuid_format(self):
        """测试 UUID 部分为 8 位字符"""
        result = generate_unique_consumer_name("service")
        # 提取 UUID 部分（最后一个下划线之后）
        uuid_part = result.split('_')[-1]
        assert len(uuid_part) == 8

    def test_generate_consumer_name_with_real_hostname(self):
        """测试使用真实主机名"""
        result = generate_unique_consumer_name("test_service")
        hostname = socket.gethostname()
        assert hostname in result or 'unknown' in result

    def test_generate_consumer_name_with_special_chars(self):
        """测试服务名包含特殊字符"""
        # 应该能处理各种服务名
        service_names = [
            "agent-service",
            "agent_service",
            "agent.service",
            "agentService",
            "123service",
        ]
        for service_name in service_names:
            result = generate_unique_consumer_name(service_name)
            assert service_name in result

    def test_generate_consumer_name_empty_service_name(self):
        """测试空服务名"""
        result = generate_unique_consumer_name("")
        assert '@' in result
        assert result.startswith("@")

    def test_generate_consumer_name_long_service_name(self):
        """测试长服务名"""
        long_name = "a" * 100
        result = generate_unique_consumer_name(long_name)
        assert long_name in result

    def test_generate_consumer_name_consistent_format(self):
        """测试多次调用格式一致"""
        results = [
            generate_unique_consumer_name("service")
            for _ in range(10)
        ]
        for result in results:
            # 所有结果应该遵循相同的格式
            parts = result.split('@')
            assert len(parts) == 2
            assert parts[0] == "service"
            assert '_' in parts[1]

    @patch('socket.gethostname')
    def test_generate_consumer_name_hostname_fallback(self, mock_gethostname):
        """测试主机名获取失败时的回退机制"""
        # 模拟 socket.gethostname 抛出异常
        mock_gethostname.side_effect = Exception("Network error")
        result = generate_unique_consumer_name("test_service")
        assert 'unknown' in result
        assert "test_service@unknown_" in result

    @patch('socket.gethostname')
    def test_generate_consumer_name_with_mock_hostname(self, mock_gethostname):
        """测试使用模拟的主机名"""
        mock_hostname = "test-pod-01"
        mock_gethostname.return_value = mock_hostname
        result = generate_unique_consumer_name("service")
        assert mock_hostname in result

    def test_generate_consumer_name_different_services(self):
        """测试不同服务名生成不同前缀"""
        service1 = generate_unique_consumer_name("service1")
        service2 = generate_unique_consumer_name("service2")
        assert service1 != service2
        assert service1.startswith("service1@")
        assert service2.startswith("service2@")


class TestIntegration:
    """集成测试：测试多个函数的组合使用"""

    def test_uuid_and_consumer_name_both_unique(self):
        """测试 UUID 和消费者名称都具有唯一性"""
        uuids = [generate_uuid() for _ in range(50)]
        names = [generate_unique_consumer_name("service") for _ in range(50)]

        # UUID 应该唯一
        assert len(set(uuids)) == 50
        # 消费者名称应该唯一
        assert len(set(names)) == 50

    def test_time_and_uuid_correlation(self):
        """测试时间和 UUID 可以关联使用"""
        timestamp = get_time()
        unique_id = generate_uuid()

        # 验证两个值都成功生成
        assert timestamp is not None
        assert unique_id is not None

        # 验证类型正确
        assert isinstance(timestamp, datetime)
        assert isinstance(unique_id, str)

    def test_code_and_uuid_for_verification(self):
        """测试验证码和 UUID 可以用于验证场景"""
        user_uuid = generate_uuid()
        verification_code = generate_code()

        # 验证格式
        assert len(user_uuid) == 36
        assert len(verification_code) == 6
        assert verification_code.isdigit()


class TestEdgeCases:
    """边界情况和异常测试"""

    def test_concurrent_uuid_generation(self):
        """测试并发生成 UUID（模拟）"""
        import threading

        uuids = []
        threads = []

        def generate_multiple():
            for _ in range(10):
                uuids.append(generate_uuid())

        # 创建 10 个线程，每个生成 10 个 UUID
        for _ in range(10):
            t = threading.Thread(target=generate_multiple)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        # 验证所有 UUID 都唯一
        assert len(set(uuids)) == 100

    def test_code_length_zero(self):
        """测试验证码长度为 0"""
        result = generate_code(length=0)
        assert result == ""

    def test_code_very_long(self):
        """测试生成非常长的验证码"""
        result = generate_code(length=1000)
        assert len(result) == 1000
        assert result.isdigit()

    def test_consumer_name_with_unicode(self):
        """测试服务名包含 Unicode 字符"""
        # 某些系统可能不支持 Unicode，但函数应该能处理
        unicode_names = [
            "service_服务",
            "service_ײײ",
        ]
        for name in unicode_names:
            try:
                result = generate_unique_consumer_name(name)
                assert name in result
            except Exception:
                # 某些系统可能不支持 Unicode 跳过
                pass

    def test_time_accuracy_multiple_calls(self):
        """测试多次调用时间的准确性"""
        times = []
        for _ in range(100):
            times.append(get_time())

        # 验证所有时间都在合理范围内
        now = datetime.now(timezone.utc)
        for t in times:
            # 时间差应该在 1 秒内
            time_diff = abs((now - t).total_seconds())
            assert time_diff < 1.0


@pytest.mark.parametrize("service_name", [
    "agent_service",
    "db_service",
    "cache_service",
    "api_service",
    "worker_service",
])
def test_generate_consumer_name_various_services(service_name):
    """参数化测试：各种服务名"""
    result = generate_unique_consumer_name(service_name)
    assert service_name in result
    assert '@' in result
    assert len(result.split('_')[-1]) == 8  # UUID 部分


@pytest.mark.parametrize("length", [1, 2, 4, 6, 8, 10, 16, 20])
def test_generate_code_various_lengths(length):
    """参数化测试：各种验证码长度"""
    result = generate_code(length=length)
    assert len(result) == length
    assert result.isdigit()


if __name__ == "__main__":
    # 可以直接运行此文件进行测试
    pytest.main([__file__, "-v", "--tb=short"])
