# qq自动回复小玩具

一个基于 NapCat 协议的 QQ 智能自动回复机器人，集成 Claude Code 实现高情商自动回复。

## 📋 项目简介

事情是这样的。
有个贴吧老哥，嘴臭功力一流，阴阳怪气点满，情商为负但攻击性拉满，群聊里一开口就能让对面破防。我们觉得这种人才不能浪费，于是把他做成机器人，让他赛博永生了。
现在这玩意能自动监听 QQ 消息，然后用老哥的风格替你输出——高情商？不存在的。低素质？那是基本盘。
简单说：你负责躺，它负责喷。
NapCat 负责偷听消息，Claude Code 负责脑补老哥会怎么回，桥接器负责把回复怼回去。整套流程全自动，你只需要扫码登录，剩下的交给这个被蒸馏的贴吧老哥赛博灵魂。
免责声明：被上传的老哥本人表示很淦，但我们已经跑路了。

## ⚙️ 环境依赖

### 1. NapCat 协议端

项目依赖 NapCat 与 QQ 进行通信，需要安装兼容的 QQ 客户端版本：

**QQ 客户端下载地址**：[QQ9.9.26.44343_x64.exe](https://dldir1.qq.com/qqfile/qq/QQNT/40d6045a/QQ9.9.26.44343_x64.exe)

> ⚠️ 注意：NapCat 对 QQ 客户端版本有严格要求，请务必使用上述版本或兼容版本。

### 2. Claude Code

项目依赖 Claude Code 的 MCP 能力进行智能回复。Claude Code 需要安装在系统中，并确保 `claude` 命令可用。

## 🚀 快速启动

### 方式一：通过 Skills 一键启动（推荐）

1. 在 Claude Code 中运行 `start-qq-assistant` Skill
2. Skill 会自动：
   - 探测 Claude 命令路径并写入 `bin/config.json`
   - 启动 NapCat 协议端（需手动扫码登录）
   - 启动消息桥接器

### 方式二：手动启动

1. **启动 NapCat**：
   ```bash
   cd .\vendor\napcat\
   start "" launcher.bat
   ```
   > ⚠️ 请在弹出的黑色窗口中完成 QQ 扫码登录

2. **启动桥接器**：
   ```bash
   cd .\bin\
   start "" qq-bridge.exe
   ```

## 📁 项目结构

```
项目根目录/
├── src/                           # 源代码
│   ├── qq_bridge.py               # 桥接器源码
│   ├── qq_tools.py                # MCP工具定义
│   └── mcp_config.json            # MCP配置
├── bin/                           # 可执行文件
│   ├── qq-bridge.exe              # 桥接器可执行文件
│   ├── config.json                # 配置文件（Claude路径、Git Bash路径）
│   └── mcp_config.json            # MCP配置
├── vendor/
│   └── napcat/                    # NapCat 协议端
│       ├── launcher.bat           # NapCat启动器
│       ├── napcat.mjs             # 主程序
│       ├── NapCatWinBootMain.exe  # 启动器
│       └── ...
└── .claude/
    └── skills/
        └── qq-bot-starter/
            └── SKILL.md           # 启动脚本
```

## ⚙️ 配置说明

### bin/config.json

配置文件包含以下内容：

```json
{
  "claude_cmd": "D:/compile_env/node_js/claude.cmd",
  "git_bash_path": "D:/Program Files/Git/bin/bash.exe"
}
```

- **claude_cmd**：Claude CLI 的路径
- **git_bash_path**：Git Bash 的路径（Windows 上 Claude Code 需要）

> 💡 如果 Skills 修改配置文件的操作没有生效，请手动检查并修改 `bin/config.json`。

## 🛠️ 技术原理

1. **NapCat 协议**：模拟 QQ 客户端与服务器通信，获取消息推送
2. **WebSocket 监听**：通过 NapCat 的 WebSocket 接口实时监听消息
3. **Claude Code MCP**：调用 Claude 的 MCP 工具能力，生成高情商回复
4. **HTTP API**：通过 NapCat 的 HTTP API 发送回复消息

## 📝 注意事项

- **端口要求**：需确保 `3000` (HTTP) 和 `3001` (WS) 端口未被占用
- **持久化**：桥接器会持续运行直到手动停止（Ctrl+C）
- **NapCat 配置**：首次运行需要扫码登录 QQ，之后会自动登录
- **版本兼容**：NapCat 对 QQ 客户端版本有严格要求，请使用指定版本

## 🤝 贡献与讨论

欢迎提交 Issue 和 PR！源代码位于 `src/` 目录下，欢迎大家讨论和优化。

