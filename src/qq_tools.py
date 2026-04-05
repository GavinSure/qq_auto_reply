from mcp import FastMCP

mcp = FastMCP("qq-bot")


@mcp.tool()
def send_qq_msg(target_id: int, message: str, is_group: bool = False) -> str:
    """发送QQ消息
    
    Args:
        target_id: 目标ID(私聊为user_id,群聊为group_id)
        message: 要发送的消息内容
        is_group: 是否为群聊
    
    Returns:
        发送结果描述
    """
    import requests
    
    endpoint = "/send_group_msg" if is_group else "/send_private_msg"
    key = "group_id" if is_group else "user_id"
    
    try:
        response = requests.post(
            "http://localhost:3001" + endpoint,
            json={key: target_id, "message": message},
            timeout=10
        )
        
        if response.status_code == 200:
            return f"发送成功: {message[:30]}..."
        else:
            return f"发送失败: HTTP {response.status_code}"
    except Exception as e:
        return f"发送异常: {e}"
