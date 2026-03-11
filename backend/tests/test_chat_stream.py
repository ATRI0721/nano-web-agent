"""
Chat API 流式接口测试脚本

功能:
1. 使用账号密码登录获取 token
2. 创建对话
3. 测试流式聊天接口

使用 urllib (Python 标准库)
"""

import json
import sys
import urllib.request
import urllib.parse
import urllib.error
from typing import Generator
from http.client import HTTPResponse


# ============================================================================
# 配置
# ============================================================================

BASE_URL = "http://localhost:8000"
API_V1_STR = "/api/v1"

# 测试账号
TEST_EMAIL = "1@q.c"
TEST_PASSWORD = "123456"

# 测试消息
TEST_MESSAGE = "你好,请介绍一下你自己"


# ============================================================================
# 工具函数
# ============================================================================

def make_request(url: str, method: str = "GET", data: dict = None,
                 headers: dict = None, timeout: int = 10) -> dict:
    """
    发送 HTTP 请求

    Args:
        url: 请求 URL
        method: 请求方法 (GET, POST)
        data: 请求数据
        headers: 请求头
        timeout: 超时时间

    Returns:
        dict: 响应 JSON 数据
    """
    if headers is None:
        headers = {}

    # 准备请求
    if data is not None:
        json_data = json.dumps(data).encode('utf-8')
        headers.setdefault('Content-Type', 'application/json')
    else:
        json_data = None

    req = urllib.request.Request(
        url,
        data=json_data,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            response_data = response.read().decode('utf-8')
            if response_data:
                return json.loads(response_data)
            return {}
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        raise Exception(f"HTTP {e.code}: {error_body}")
    except urllib.error.URLError as e:
        raise Exception(f"连接失败: {e.reason}")


def check_server_health() -> bool:
    """
    检查服务器健康状态

    Returns:
        bool: 服务器是否正常
    """
    print(f"\n{'='*60}")
    print("0. 检查服务状态")
    print(f"{'='*60}")

    try:
        data = make_request(f"{BASE_URL}/health", timeout=5)
        print(f"[OK] 服务器运行正常")
        print(f"   状态: {data.get('status')}")
        services = data.get('services', {})
        for svc_name, svc_status in services.items():
            status_icon = "[OK]" if svc_status == "running" else "[WARN]"
            print(f"   {status_icon} {svc_name.upper()} 服务: {svc_status}")
        return True
    except Exception as e:
        print(f"[ERROR] 无法连接到服务器: {e}")
        print(f"   请确认服务器是否运行在 {BASE_URL}")
        return False


def login_password(email: str, password: str) -> dict:
    """
    使用密码登录获取 token

    Args:
        email: 邮箱
        password: 密码

    Returns:
        dict: 包含用户信息和 token 的响应
    """
    print(f"\n{'='*60}")
    print("1. 登录")
    print(f"{'='*60}")

    url = f"{BASE_URL}{API_V1_STR}/user/login/password"
    payload = {
        "email": email,
        "password": password
    }

    print(f"请求 URL: {url}")
    print(f"请求参数: email={email}, password=***")

    data = make_request(url, "POST", payload)

    token = data.get("access_token")
    user = data.get("user")

    print(f"[OK] 登录成功")
    print(f"   用户 ID: {user.get('id')}")
    print(f"   用户名: {user.get('username') or user.get('email')}")
    print(f"   Token: {token[:50]}..." if len(token) > 50 else f"   Token: {token}")

    return {
        "token": token,
        "user": user
    }


def create_conversation(token: str, title: str = "测试对话") -> dict:
    """
    创建对话

    Args:
        token: 认证 token
        title: 对话标题

    Returns:
        dict: 创建的对话信息
    """
    print(f"\n{'='*60}")
    print("2. 创建对话")
    print(f"{'='*60}")

    url = f"{BASE_URL}{API_V1_STR}/conversations/"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    payload = {
        "conversation": {
            "title": title
        }
    }

    print(f"请求 URL: {url}")
    print(f"对话标题: {title}")

    data = make_request(url, "POST", payload, headers=headers)

    print(f"[OK] 创建对话成功")
    print(f"   对话 ID: {data.get('id')}")
    print(f"   对话标题: {data.get('title')}")

    return data


def stream_chat_completion(
    token: str,
    conversation_id: str,
    message: str
) -> Generator[dict, None, None]:
    """
    流式聊天补全

    Args:
        token: 认证 token
        conversation_id: 对话 ID
        message: 用户消息

    Yields:
        dict: 每个 SSE 事件的数据
    """
    print(f"\n{'='*60}")
    print("3. 流式聊天")
    print(f"{'='*60}")

    url = f"{BASE_URL}{API_V1_STR}/chat/completions?conversation_id={conversation_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "message_content": message
    }

    print(f"请求 URL: {url}")
    print(f"对话 ID: {conversation_id}")
    print(f"用户消息: {message}")
    print(f"\n{'─'*60}")
    print("流式响应:")
    print(f"{'─'*60}")

    # 准备请求
    json_data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        url,
        data=json_data,
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status != 200:
                error_body = response.read().decode('utf-8')
                print(f"\n[ERROR] 流式请求失败: {response.status}")
                print(f"错误内容: {error_body}")
                raise Exception(f"流式请求失败: {response.status}")

            # 读取流式响应 - 使用字节块读取提高效率
            buffer = b""
            for chunk in iter(lambda: response.read(4096), b''):
                buffer += chunk

                # 按行分割处理
                while b'\n' in buffer:
                    line_bytes, buffer = buffer.split(b'\n', 1)

                    # 跳过空行
                    if not line_bytes:
                        continue

                    try:
                        line = line_bytes.decode('utf-8')
                    except UnicodeDecodeError:
                        # 可能是 UTF-8 多字节字符被截断，保留在缓冲区
                        buffer = line_bytes + buffer
                        continue

                    if line.startswith("data: "):
                        data_str = line[6:]  # 去掉 "data: " 前缀
                        if data_str.strip():  # 跳过空数据
                            try:
                                data = json.loads(data_str)
                                yield data
                            except json.JSONDecodeError as e:
                                print(f"\n[WARN] 无法解析的 JSON: {data_str[:100]}... (错误: {e})")

    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"\n[ERROR] 流式请求失败: {e.code}")
        print(f"错误内容: {error_body}")
        raise Exception(f"流式请求失败: {e.code}")
    except urllib.error.URLError as e:
        print(f"\n[ERROR] 连接失败: {e.reason}")
        raise Exception(f"连接失败: {e.reason}")


# ============================================================================
# 主测试函数
# ============================================================================

def test_chat_stream():
    """
    完整的流式聊天测试流程
    """
    print("\n" + "="*60)
    print("Chat API 流式接口测试")
    print("="*60)

    try:
        # 0. 检查服务器状态
        if not check_server_health():
            print("\n[ERROR] 服务器未就绪,测试终止")
            return

        # 1. 登录获取 token
        login_result = login_password(TEST_EMAIL, TEST_PASSWORD)
        token = login_result["token"]

        # 2. 创建对话
        conversation = create_conversation(token)
        conversation_id = conversation["id"]

        # 3. 流式聊天
        message_content = ""
        tool_calls = []
        tool_results = []

        for event in stream_chat_completion(
            token,
            conversation_id,
            TEST_MESSAGE
        ):
            event_type = event.get("type")

            if event_type == "init":
                print(f"\n[INIT] 初始化")
                print(f"   对话 ID: {event.get('conversation_id')}")
                print(f"   用户消息 ID: {event.get('user_message_id')}")

            elif event_type == "start":
                print(f"\n[START] AI 开始处理")
                print(f"   AI 消息 ID: {event.get('ai_message_id')}")

            elif event_type == "message":
                content = event.get("content", "")
                message_content += content
                print(content, end="", flush=True)

            elif event_type == "tool_call":
                print(f"\n\n[TOOL_CALL] 调用工具")
                for tc in event.get("tool_calls", []):
                    print(f"   工具 ID: {tc.get('id')}")
                    print(f"   工具名称: {tc.get('name')}")
                    print(f"   参数: {json.dumps(tc.get('arguments'), ensure_ascii=False)}")
                    tool_calls.append(tc)

            elif event_type == "tool_result":
                print(f"\n[TOOL_RESULT] 工具执行结果")
                for tr in event.get("tool_results", []):
                    print(f"   工具 ID: {tr.get('id')}")
                    print(f"   工具名称: {tr.get('name')}")
                    print(f"   成功: {tr.get('success')}")
                    if tr.get('result'):
                        result_str = tr.get('result')
                        if len(result_str) > 100:
                            print(f"   结果: {result_str[:100]}...")
                        else:
                            print(f"   结果: {result_str}")
                    if tr.get('error'):
                        print(f"   错误: {tr.get('error')}")
                    tool_results.append(tr)

            elif event_type == "done":
                print(f"\n\n[DONE] 完成")
                break

            elif event_type == "error":
                print(f"\n\n[ERROR] 错误")
                print(f"   错误信息: {event.get('message')}")
                break

        # 4. 统计信息
        print(f"\n{'='*60}")
        print("测试完成")
        print(f"{'='*60}")
        print(f"完整回复长度: {len(message_content)} 字符")
        print(f"工具调用次数: {len(tool_calls)}")
        print(f"工具结果数量: {len(tool_results)}")

    except KeyboardInterrupt:
        print("\n\n[WARN] 测试被用户中断")
    except Exception as e:
        print(f"\n\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()


# ============================================================================
# 工具调用测试
# ============================================================================

def test_tool_calling():
    """
    测试工具调用场景
    """
    print("\n" + "="*60)
    print("Chat API 工具调用测试")
    print("="*60)

    try:
        # 0. 检查服务器状态
        if not check_server_health():
            print("\n[ERROR] 服务器未就绪,测试终止")
            return

        # 1. 登录获取 token
        login_result = login_password(TEST_EMAIL, TEST_PASSWORD)
        token = login_result["token"]

        # 2. 创建对话
        conversation = create_conversation(token, "工具调用测试")
        conversation_id = conversation["id"]

        # 3. 流式聊天 - 测试工具调用
        tool_test_messages = [
            "搜索查看今天北京的天气？",  # 可能触发天气工具
        ]

        for test_msg in tool_test_messages:
            print(f"\n{'='*60}")
            print(f"测试消息: {test_msg}")
            print(f"{'='*60}")

            message_content = ""
            tool_calls = []
            tool_results = []

            for event in stream_chat_completion(
                token,
                conversation_id,
                test_msg
            ):
                event_type = event.get("type")

                if event_type == "init":
                    print(f"\n[INIT] 初始化")
                    print(f"   对话 ID: {event.get('conversation_id')}")
                    print(f"   用户消息 ID: {event.get('user_message_id')}")

                elif event_type == "start":
                    print(f"\n[START] AI 开始处理")
                    print(f"   AI 消息 ID: {event.get('ai_message_id')}")

                elif event_type == "message":
                    content = event.get("content", "")
                    message_content += content
                    print(content, end="", flush=True)

                elif event_type == "tool_call":
                    print(f"\n\n[TOOL_CALL] 调用工具")
                    for tc in event.get("tool_calls", []):
                        print(f"   工具 ID: {tc.get('id')}")
                        print(f"   工具名称: {tc.get('name')}")
                        args = tc.get('arguments', {})
                        print(f"   参数: {json.dumps(args, ensure_ascii=False)}")
                        tool_calls.append(tc)

                elif event_type == "tool_result":
                    print(f"\n[TOOL_RESULT] 工具执行结果")
                    for tr in event.get("tool_results", []):
                        print(f"   工具 ID: {tr.get('id')}")
                        print(f"   成功: {tr.get('success')}")
                        if tr.get('result'):
                            result_str = str(tr.get('result'))
                            if len(result_str) > 200:
                                print(f"   结果: {result_str[:200]}...")
                            else:
                                print(f"   结果: {result_str}")
                        if tr.get('error'):
                            print(f"   错误: {tr.get('error')}")
                        tool_results.append(tr)

                elif event_type == "done":
                    print(f"\n\n[DONE] 完成")
                    break

                elif event_type == "error":
                    print(f"\n\n[ERROR] 错误")
                    print(f"   错误信息: {event.get('message')}")
                    break

            # 统计信息
            print(f"\n{'─'*60}")
            print("结果统计:")
            print(f"{'─'*60}")
            print(f"完整回复长度: {len(message_content)} 字符")
            print(f"工具调用次数: {len(tool_calls)}")
            print(f"工具结果数量: {len(tool_results)}")

            # 验证工具调用
            if tool_calls:
                print(f"\n[验证] ✓ 成功触发工具调用")
                for tc in tool_calls:
                    print(f"   - {tc.get('name')}: {tc.get('id')}")
            else:
                print(f"\n[验证] ⚠ 未触发工具调用（AI 可能选择直接回答）")

    except KeyboardInterrupt:
        print("\n\n[WARN] 测试被用户中断")
    except Exception as e:
        print(f"\n\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()


def test_error_handling():
    """
    测试错误处理场景
    """
    print("\n" + "="*60)
    print("Chat API 错误处理测试")
    print("="*60)

    try:
        # 0. 检查服务器状态
        if not check_server_health():
            print("\n[ERROR] 服务器未就绪,测试终止")
            return

        # 1. 登录获取 token
        login_result = login_password(TEST_EMAIL, TEST_PASSWORD)
        token = login_result["token"]

        # 2. 创建对话
        conversation = create_conversation(token, "错误处理测试")
        conversation_id = conversation["id"]

        # 3. 测试无效的对话 ID
        print(f"\n{'='*60}")
        print("测试: 无效的对话 ID")
        print(f"{'='*60}")

        invalid_id = "00000000-0000-0000-0000-000000000000"

        try:
            for event in stream_chat_completion(
                token,
                invalid_id,
                "你好"
            ):
                # 应该返回错误事件
                if event.get("type") == "error":
                    print(f"[OK] 收到错误事件: {event.get('message')}")
                    break
                elif event.get("type") == "done":
                    print(f"[WARN] 意外成功完成")
                    break
            else:
                print(f"[WARN] 流意外结束")
        except Exception as e:
            print(f"[OK] 预期的异常: {e}")

    except KeyboardInterrupt:
        print("\n\n[WARN] 测试被用户中断")
    except Exception as e:
        print(f"\n\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()


# ============================================================================
# 运行入口
# ============================================================================

if __name__ == "__main__":
    # 设置控制台编码为 UTF-8 (Windows 兼容)
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

    # 选择要运行的测试
    import argparse

    parser = argparse.ArgumentParser(description="Chat API 流式接口测试")
    parser.add_argument(
        "--test",
        choices=["basic", "tool", "error", "all"],
        default="basic",
        help="选择测试类型: basic(基础聊天), tool(工具调用), error(错误处理), all(全部)"
    )

    args = parser.parse_args()

    if args.test == "basic":
        test_chat_stream()
    elif args.test == "tool":
        test_tool_calling()
    elif args.test == "error":
        test_error_handling()
    elif args.test == "all":
        print("\n" + "█"*60)
        print("运行完整测试套件")
        print("█"*60)

        test_chat_stream()
        print("\n\n")

        test_tool_calling()
        print("\n\n")

        test_error_handling()

        print("\n" + "█"*60)
        print("测试套件全部完成!")
        print("█"*60)
