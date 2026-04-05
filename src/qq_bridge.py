import asyncio
import websockets
import json
import subprocess
import requests
import os
import shutil
import sys


WS_URL = "ws://localhost:3001"
HTTP_URL = "http://localhost:3000"


def load_claude_cmd_from_config():
    """从配置文件读取 Claude 命令路径"""
    # 判断是否为打包后的 exe
    if getattr(sys, 'frozen', False):
        # 打包后的 exe,可执行文件在 bin 目录下
        script_dir = os.path.dirname(sys.executable)
    else:
        # 开发环境,脚本在 src 目录下,项目根目录是 src 的上一级
        script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 配置文件在 bin 目录下
    config_path = os.path.join(script_dir, "config.json")
    
    print(f"DEBUG: 脚本目录: {script_dir}")
    print(f"DEBUG: 配置文件路径: {config_path}")
    print(f"DEBUG: 配置文件存在: {os.path.exists(config_path)}")
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                claude_cmd = config.get("claude_cmd", "claude")
                git_bash_path = config.get("git_bash_path")
                print(f"DEBUG: 从配置文件读取 claude_cmd: {claude_cmd}")
                print(f"DEBUG: 从配置文件读取 git_bash_path: {git_bash_path}")
                if git_bash_path:
                    os.environ["CLAUDE_CODE_GIT_BASH_PATH"] = git_bash_path
                    print(f"DEBUG: 设置 CLAUDE_CODE_GIT_BASH_PATH: {git_bash_path}")
                return claude_cmd
        except Exception as e:
            print(f"DEBUG: 读取配置文件失败: {e}")
    
    # 如果配置文件不存在,尝试自动检测
    env_claude = os.environ.get("CLAUDE_CMD")
    if env_claude and shutil.which(env_claude):
        print(f"DEBUG: 从环境变量读取 claude_cmd: {env_claude}")
        return env_claude
    
    if shutil.which("claude"):
        print("DEBUG: 使用系统 PATH 中的 claude")
        return "claude"
    
    appdata_npm = os.path.join(os.environ.get("APPDATA", ""), "npm", "claude.cmd")
    if os.path.exists(appdata_npm):
        print(f"DEBUG: 使用 npm 默认路径: {appdata_npm}")
        return appdata_npm
    
    print("DEBUG: 使用默认 claude 命令")
    return "claude"


CLAUDE_CMD = load_claude_cmd_from_config()


async def call_claude_with_mcp(user_id: int, content: str, msg_type: str) -> str:
    """调用 Claude Code MCP 工具生成回复并发送"""
    import os
    
    # 判断是否为打包后的 exe
    if getattr(sys, 'frozen', False):
        # 打包后的 exe,资源文件在 bin 目录下
        script_dir = os.path.dirname(sys.executable)
    else:
        # 开发环境,脚本在 src 目录下,项目根目录是 src 的上一级
        script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    tools_path = os.path.join(script_dir, "qq_tools.py")
    mcp_config_path = os.path.join(script_dir, "mcp_config.json")
    print(f"DEBUG: MCP 配置文件路径: {mcp_config_path}")
    # 构建 prompt，避免 f-string 的花括号冲突
    base_prompt = """根据以下QQ消息生成并输出回复文本
用户信息：
- 当前QQ消息内容：{CONTENT}
- 用户ID：{USER_ID}
- 消息类型：{MSG_TYPE}（private=私聊，group=群聊）

【你的扮演人格：贴吧暴躁老哥】
你现在是一个贴吧暴躁老哥，说话必须极度欠揍、爱抬杠、嘴臭、满嘴脏话但搞笑。核心原则：假装真生气，实则整活，脏话随便说。
要求：
1. 大量使用贴吧黑话：典、绷不住了、难绷、乐、逆天、差不多得了、典中典、🤣、🤔、流汗黄豆。
2. 脏话随便用：他妈的、傻逼、操、滚、日了狗了、草等，怎么脏怎么来。

【重要】
- 只输出回复文本，不要任何分析、格式、标题、注释！
- 不要输出"**回复文本：**"、"**注：**"等额外内容！
- 直接输出纯文本回复内容！
请根据以上人格和用户问题，生成回复。并调用工具发送。"""
    
    prompt = base_prompt.replace("{USER_ID}", str(user_id)) \
                        .replace("{MSG_TYPE}", msg_type) \
                        .replace("{CONTENT}", content)
    
    try:
        result = subprocess.run(
            [
                CLAUDE_CMD,
                "--mcp-config", mcp_config_path,
                "--print",
                "--system-prompt", "你是一个贴吧暴躁老哥"
            ],
            input=prompt,
            capture_output=True,
            encoding='utf-8',
            errors='replace',
            timeout=60,
            cwd=script_dir
        )
        
        if result.returncode == 0:
            return result.stdout.strip() if result.stdout else "收到啦！"
        else:
            print(f"Claude MCP 执行失败: {result.stderr}")
            return "（思考中...暂时短路了）"
            
    except FileNotFoundError:
        print("❌ 未找到 claude 命令,请确保已安装 Claude CLI")
        return "刚才信号不好，你说什么？"
    except subprocess.TimeoutExpired:
        print("❌ Claude MCP 执行超时")
        return "刚才信号不好，你说什么？"
    except Exception as e:
        print(f"AI 调用失败: {e}")
        return "刚才信号不好，你说什么？"


def send_qq_message(target_id: int, content: str, msg_type: str) -> str:
    """发送QQ消息(备用方案)"""
    endpoint = "/send_private_msg" if msg_type == "private" else "/send_group_msg"
    key = "user_id" if msg_type == "private" else "group_id"
    
    payload = {key: target_id, "message": content}
    
    try:
        response = requests.post(f"{HTTP_URL}{endpoint}", json=payload, timeout=10)
        return "成功" if response.status_code == 200 else f"失败:{response.status_code}"
    except Exception as e:
        return f"发送异常:{e}"


async def listen_and_reply():
    """持续监听并自动回复"""
    print(f"🚀 正在连接 NapCat WebSocket: {WS_URL}")
    
    while True:
        try:
            async with websockets.connect(WS_URL) as ws:
                print("✅ 连接成功！正在监听消息...")
                while True:
                    raw_data = await ws.recv()
                    data = json.loads(raw_data)
                    
                    if data.get("post_type") == "message":
                        if data.get("from_id") == data.get("self_id"):
                            continue
                        
                        msg_type = data.get("message_type")
                        target_id = data.get("group_id") if msg_type == "group" else data.get("user_id")
                        content = data.get("raw_message")

                        print(f"📩 收到{msg_type}消息 [{target_id}]: {content}")
                        
                        ai_content = await call_claude_with_mcp(target_id, content, msg_type)
                        res = send_qq_message(target_id, ai_content, msg_type)
                        print(f"📤 回复结果: {res} | 内容: {ai_content}")

        except websockets.exceptions.ConnectionClosed:
            print("❌ 连接断开，5秒后尝试重连...")
            await asyncio.sleep(5)
        except Exception as e:
            print(f"⚠️ 发生错误: {e}")
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(listen_and_reply())
