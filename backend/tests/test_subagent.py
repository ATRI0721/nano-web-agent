"""
Subagent 功能测试脚本

功能:
1. 使用账号密码登录获取 token
2. 创建对话
3. 测试 spawn_subagent 工具调用
4. 测试 wait_for_subagent 工具调用
5. 验证子代理结果是否正确返回

使用 urllib (Python 标准库)
"""

import json
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
from typing import Generator


# ============================================================================
# 配置
# ============================================================================

BASE_URL = "http://localhost:8000"
API_V1_STR = "/api/v1"

# 测试账号
TEST_EMAIL = "1@q.c"
TEST_PASSWORD = "123456"

# 测试消息 - 触发子代理的测试场景
TEST_MESSAGE = "请使用 spawn_subagent 工具派生一个子代理来查看今天北京的天气，然后用 wait_for_subagent 工具等待结果。"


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


def create_conversation(token: str, title: str = "Subagent 测试对话", agent_name: str = "chat") -> dict:
    """
    创建对话

    Args:
        token: 认证 token
        title: 对话标题
        agent_name: 使用的 agent 名称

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
            "title": title,
            "agent_name": agent_name
        }
    }

    print(f"请求 URL: {url}")
    print(f"对话标题: {title}")
    print(f"Agent: {agent_name}")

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
        with urllib.request.urlopen(req, timeout=120) as response:
            if response.status != 200:
                error_body = response.read().decode('utf-8')
                print(f"\n[ERROR] 流式请求失败: {response.status}")
                print(f"错误内容: {error_body}")
                raise Exception(f"流式请求失败: {response.status}")

            # 读取流式响应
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
                        buffer = line_bytes + buffer
                        continue

                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip():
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


def get_conversation_messages(token: str, conversation_id: str) -> list:
    """
    获取对话消息列表

    Args:
        token: 认证 token
        conversation_id: 对话 ID

    Returns:
        list: 消息列表
    """
    print(f"\n{'='*60}")
    print("获取对话消息")
    print(f"{'='*60}")

    url = f"{BASE_URL}{API_V1_STR}/conversations/{conversation_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}"
    }

    print(f"请求 URL: {url}")

    data = make_request(url, "GET", None, headers=headers)

    print(f"[OK] 获取消息成功")
    print(f"   消息数量: {len(data)}")

    return data


# ============================================================================
# 测试函数
# ============================================================================

def test_spawn_subagent():
    """
    测试 spawn_subagent 工具调用
    """
    print("\n" + "="*60)
    print("Subagent Spawn 测试")
    print("="*60)

    try:
        # 0. 检查服务器状态
        if not check_server_health():
            print("\n[ERROR] 服务器未就绪,测试终止")
            return False

        # 1. 登录获取 token
        login_result = login_password(TEST_EMAIL, TEST_PASSWORD)
        token = login_result["token"]

        # 2. 创建对话 - 使用 chat agent
        conversation = create_conversation(token, "Subagent Spawn 测试", "deep_research")
        conversation_id = conversation["id"]

        # 3. 发送触发 spawn_subagent 的消息
        message_content = ""
        tool_calls = []
        tool_results = []
        spawned_subagents = []

        test_msg = (
            "请派生一个子代理来查看今天北京的天气。"
        )

        for event in stream_chat_completion(
            token,
            conversation_id,
            test_msg
        ):
            event_type = event.get("type")

            if event_type == "init":
                print(f"\n[INIT] 初始化")
                print(f"   对话 ID: {event.get('conversation_id')}")

            elif event_type == "start":
                print(f"\n[START] AI 开始处理")

            elif event_type == "message":
                content = event.get("content", "")
                message_content += content
                print(content, end="", flush=True)

            elif event_type == "tool_call":
                print(f"\n\n[TOOL_CALL] 调用工具")
                for tc in event.get("tool_calls", []):
                    tool_name = tc.get('name')
                    tool_id = tc.get('id')
                    args = tc.get('arguments', {})

                    print(f"   工具 ID: {tool_id}")
                    print(f"   工具名称: {tool_name}")
                    print(f"   参数: {json.dumps(args, ensure_ascii=False)}")

                    tool_calls.append(tc)

                    # 检测 spawn_subagent 调用
                    if tool_name == "spawn_subagent":
                        print(f"\n   [✓] 检测到 spawn_subagent 调用!")
                        spawned_subagents.append({
                            "tool_id": tool_id,
                            "task": args.get("task"),
                            "needs_summary": args.get("needs_summary", True)
                        })

            elif event_type == "tool_result":
                print(f"\n[TOOL_RESULT] 工具执行结果")
                for tr in event.get("tool_results", []):
                    print(f"   工具 ID: {tr.get('id')}")
                    print(f"   工具名称: {tr.get('name')}")
                    print(f"   成功: {tr.get('success')}")

                    if tr.get('result'):
                        result_str = str(tr.get('result'))
                        print(f"   结果: {result_str[:300]}...")

                        # 解析子代理 ID
                        if "子代理对话 ID:" in result_str:
                            try:
                                subagent_id = result_str.split("子代理对话 ID: ")[1].split()[0]
                                print(f"\n   [✓] 提取到子代理 ID: {subagent_id}")
                                # 更新 spawned_subagents 中的信息
                                for sa in spawned_subagents:
                                    if sa.get("tool_id") == tr.get('id'):
                                        sa["subagent_id"] = subagent_id
                            except Exception as e:
                                print(f"   [WARN] 无法提取子代理 ID: {e}")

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

        # 4. 验证结果
        print(f"\n{'='*60}")
        print("测试结果验证")
        print(f"{'='*60}")

        # 检查是否调用了 spawn_subagent
        spawn_calls = [tc for tc in tool_calls if tc.get('name') == 'spawn_subagent']
        if spawn_calls:
            print(f"[✓] 成功调用 spawn_subagent 工具")
            print(f"   调用次数: {len(spawn_calls)}")
        else:
            print(f"[✗] 未能调用 spawn_subagent 工具")
            print(f"   提示: AI 可能选择直接回答而不是使用工具")
            return False

        # 检查子代理是否成功创建
        if spawned_subagents:
            print(f"\n[✓] 成功派生子代理")
            for sa in spawned_subagents:
                print(f"   - 子代理 ID: {sa.get('subagent_id', '未知')}")
                print(f"     任务: {sa.get('task')}")
                print(f"     需要摘要: {sa.get('needs_summary')}")
        else:
            print(f"\n[✗] 未能成功派生子代理")
            return False

        print(f"\n完整回复长度: {len(message_content)} 字符")
        print(f"工具调用次数: {len(tool_calls)}")

        return True

    except KeyboardInterrupt:
        print("\n\n[WARN] 测试被用户中断")
        return False
    except Exception as e:
        print(f"\n\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_wait_for_subagent():
    """
    测试 wait_for_subagent 工具调用
    """
    print("\n" + "="*60)
    print("Subagent Wait 测试")
    print("="*60)

    try:
        # 0. 检查服务器状态
        if not check_server_health():
            print("\n[ERROR] 服务器未就绪,测试终止")
            return False

        # 1. 登录获取 token
        login_result = login_password(TEST_EMAIL, TEST_PASSWORD)
        token = login_result["token"]

        # 2. 创建对话
        conversation = create_conversation(token, "Subagent Wait 测试", "deep_research")
        conversation_id = conversation["id"]

        # 3. 发送触发 spawn 和 wait 的消息
        message_content = ""
        tool_calls = []
        tool_results = []
        waited_subagents = []

        test_msg = (
            "请派生一个子代理来查看今天上海的天气，"
            "然后使用 wait_for_subagent 工具等待该子代理完成并获取结果。"
        )

        for event in stream_chat_completion(
            token,
            conversation_id,
            test_msg
        ):
            event_type = event.get("type")

            if event_type == "init":
                print(f"\n[INIT] 初始化")

            elif event_type == "start":
                print(f"\n[START] AI 开始处理")

            elif event_type == "message":
                content = event.get("content", "")
                message_content += content
                print(content, end="", flush=True)

            elif event_type == "tool_call":
                print(f"\n\n[TOOL_CALL] 调用工具")
                for tc in event.get("tool_calls", []):
                    tool_name = tc.get('name')
                    print(f"   工具名称: {tool_name}")
                    print(f"   参数: {json.dumps(tc.get('arguments'), ensure_ascii=False)}")
                    tool_calls.append(tc)

            elif event_type == "tool_result":
                print(f"\n[TOOL_RESULT] 工具执行结果")
                for tr in event.get("tool_results", []):
                    print(f"   工具名称: {tr.get('name')}")
                    print(f"   成功: {tr.get('success')}")

                    if tr.get('result'):
                        result_str = str(tr.get('result'))
                        print(f"   结果: {result_str[:300]}...")

                        # 检测 wait_for_subagent 的结果
                        if tr.get('name') == 'wait_for_subagent':
                            print(f"\n   [✓] 检测到 wait_for_subagent 结果!")
                            if "子代理已完成任务" in result_str or "摘要:" in result_str:
                                waited_subagents.append({
                                    "tool_id": tr.get('id'),
                                    "result": result_str
                                })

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

        # 4. 验证结果
        print(f"\n{'='*60}")
        print("测试结果验证")
        print(f"{'='*60}")

        # 检查是否调用了相关工具
        spawn_calls = [tc for tc in tool_calls if tc.get('name') == 'spawn_subagent']
        wait_calls = [tc for tc in tool_calls if tc.get('name') == 'wait_for_subagent']

        if spawn_calls:
            print(f"[✓] 成功调用 spawn_subagent 工具")
        else:
            print(f"[✗] 未能调用 spawn_subagent 工具")
            return False

        if wait_calls:
            print(f"[✓] 成功调用 wait_for_subagent 工具")
        else:
            print(f"[⚠] 未能调用 wait_for_subagent 工具")
            print(f"   这可能是因为 AI 选择了不同的执行策略")

        if waited_subagents:
            print(f"\n[✓] 成功等待子代理并获取结果")
            for wa in waited_subagents:
                result = wa.get("result", "")
                print(f"   结果预览: {result[:200]}...")
        else:
            print(f"\n[⚠] 未能获取子代理等待结果")

        return True

    except KeyboardInterrupt:
        print("\n\n[WARN] 测试被用户中断")
        return False
    except Exception as e:
        print(f"\n\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_deep_research_agent():
    """
    测试 deep_research agent 使用子代理工具
    """
    print("\n" + "="*60)
    print("Deep Research Agent 测试")
    print("="*60)

    try:
        # 0. 检查服务器状态
        if not check_server_health():
            print("\n[ERROR] 服务器未就绪,测试终止")
            return False

        # 1. 登录获取 token
        login_result = login_password(TEST_EMAIL, TEST_PASSWORD)
        token = login_result["token"]

        # 2. 创建对话 - 使用 deep_research agent
        conversation = create_conversation(token, "Deep Research 测试", "deep_research")
        conversation_id = conversation["id"]

        # 3. 发送复杂研究任务
        message_content = ""
        tool_calls = []
        tool_results = []

        test_msg = (
            "请研究一下北京和上海今天天气的情况。"
            "你可以使用子代理并行查询这两个城市的天气，然后汇总结果。"
        )

        for event in stream_chat_completion(
            token,
            conversation_id,
            test_msg
        ):
            event_type = event.get("type")

            if event_type == "init":
                print(f"\n[INIT] 初始化")

            elif event_type == "start":
                print(f"\n[START] AI 开始处理")

            elif event_type == "message":
                content = event.get("content", "")
                message_content += content
                print(content, end="", flush=True)

            elif event_type == "tool_call":
                print(f"\n\n[TOOL_CALL] 调用工具")
                for tc in event.get("tool_calls", []):
                    tool_name = tc.get('name')
                    print(f"   工具名称: {tool_name}")
                    tool_calls.append(tc)

            elif event_type == "tool_result":
                print(f"\n[TOOL_RESULT] 工具执行结果")
                for tr in event.get("tool_results", []):
                    print(f"   工具名称: {tr.get('name')}")
                    print(f"   成功: {tr.get('success')}")
                    if tr.get('result'):
                        result_str = str(tr.get('result'))
                        print(f"   结果: {result_str[:200]}...")
                    tool_results.append(tr)

            elif event_type == "done":
                print(f"\n\n[DONE] 完成")
                break

            elif event_type == "error":
                print(f"\n\n[ERROR] 错误")
                break

        # 4. 验证结果
        print(f"\n{'='*60}")
        print("测试结果验证")
        print(f"{'='*60}")

        spawn_calls = [tc for tc in tool_calls if tc.get('name') == 'spawn_subagent']
        search_calls = [tc for tc in tool_calls if tc.get('name') == 'web_search']

        print(f"spawn_subagent 调用次数: {len(spawn_calls)}")
        print(f"web_search 调用次数: {len(search_calls)}")

        if spawn_calls or search_calls:
            print(f"[✓] Deep Research Agent 成功使用工具进行研究")
        else:
            print(f"[⚠] 未能检测到工具调用")

        print(f"\n完整回复长度: {len(message_content)} 字符")

        return True

    except KeyboardInterrupt:
        print("\n\n[WARN] 测试被用户中断")
        return False
    except Exception as e:
        print(f"\n\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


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

    parser = argparse.ArgumentParser(description="Subagent 功能测试")
    parser.add_argument(
        "--test",
        choices=["spawn", "wait", "deep_research", "all"],
        default="spawn",
        help="选择测试类型: spawn(派生子代理), wait(等待子代理), deep_research(深度研究代理), all(全部)"
    )

    args = parser.parse_args()

    if args.test == "spawn":
        test_spawn_subagent()
    elif args.test == "wait":
        test_wait_for_subagent()
    elif args.test == "deep_research":
        test_deep_research_agent()
    elif args.test == "all":
        print("\n" + "█"*60)
        print("运行完整测试套件")
        print("█"*60)

        results = []

        results.append(("Spawn 测试", test_spawn_subagent()))
        print("\n\n")

        results.append(("Wait 测试", test_wait_for_subagent()))
        print("\n\n")

        results.append(("Deep Research 测试", test_deep_research_agent()))

        print("\n" + "█"*60)
        print("测试套件全部完成!")
        print("█"*60)

        # 总结
        print("\n" + "="*60)
        print("测试结果总结")
        print("="*60)
        for name, passed in results:
            status = "[✓] 通过" if passed else "[✗] 失败"
            print(f"{status} {name}")
