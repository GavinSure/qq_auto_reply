---
name: "start-qq-assistant"
description: "自动化启动 QQ 机器人服务：包含协议端引导、环境自检及消息桥接器挂载。"
---

# QQ 智能助理启动器

执行此 Skill 将引导用户完成 QQ 机器人的完整部署与运行。

## 🛠️ 执行步骤 (Execution Flow)

1. **探测环境 (Environment Check)**：
   - 自动在系统中搜索 `claude` 命令的路径。
   - 检查顺序：系统环境变量 -> `shutil.which` -> Windows 默认 npm 路径 (`%AppData%\npm\claude.cmd`)
   - 在 `bin/config.json` 配置文件中,写入 `claude_cmd` 路径。
   - 检查 `git_bash_path` 是否存在,并写入 `bin/config.json` 路径。

2. **启动协议端 (Protocol Layer)**：
   - 检查 NapCat 是否已安装在 `vendor/napcat/` 目录下。
   - 先切换到 `vendor/napcat` 目录,然后运行 `launcher.bat`。
   - 提示用户：**"请在弹出的黑色窗口中完成 QQ 扫码登录"**。
   - **命令**: `cd .\\vendor\\napcat && start "" launcher.bat`

3. **启动桥接器 (Bridge Layer)**：
   - 确认 `bin/qq-bridge.exe` 存在于项目根目录下。
   - 使用 `start` 命令在新窗口中运行 `bin/qq-bridge.exe`。
   - 确保 `CLAUDE_CMD` 已成功传递给该进程。
   - 先切换到`bin`,然后运行 `qq-bridge.exe`。
   - **命令**: `cd .\\bin && start "" qq-bridge.exe`
   - **注意**：所有路径均为相对路径,打包分发时保持目录结构即可。

## 📁 项目结构

```
项目根目录/
├── src/                           # 源代码
│   ├── qq_bridge.py               # 桥接器源码
│   ├── qq_tools.py                # MCP工具定义
│   └── mcp_config.json            # MCP配置
├── bin/                           # 可执行文件
│   └── qq-bridge.exe              # 桥接器可执行文件
├── vendor/
│   └── napcat/                    # NapCat 协议端
│       ├── launcher.bat           # NapCat启动器
│       ├── napcat.mjs             # 主程序
│       ├── NapCatWinBootMain.exe  # 启动器
│       └── ...
└── .claude/
    └── skills/
        └── qq-bot-starter/
            └── SKILL.md           # 本文件
```

## ⚠️ 注意事项

- **分发友好**：该 Skill 会自动处理不同用户的 Claude 安装路径差异。
- **端口要求**：需确保 `3000` (HTTP) 和 `3001` (WS) 端口未被占用。
- **持久化**：桥接器会持续运行直到手动停止（Ctrl+C）。
- **NapCat 配置**：首次运行需要扫码登录QQ,之后会自动登录。

## 💡 使用示例

用户输入：
> "启动我的 QQ 机器人"
> "Run the QQ assistant"


