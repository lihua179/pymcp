# py-mcp-call 使用指南 (v1.1.0 优化版)

## 🚀 核心优势：为什么选择 v1.1.0？

在之前的版本中，每次调用 MCP 服务都会重新启动一个新的子进程（npx），这导致了巨大的性能开销（每次调用约 1-2 秒）。

**新版本改进：**
- **长连接管理**：服务进程在第一次调用时启动，之后保持待命状态，后续调用几乎瞬时完成。
- **智能过滤**：MCP Server 运行时的调试日志（非 JSON 输出）会自动被过滤，不再导致解析报错。
- **Agent 友好**：直接提供 `get_llm_tools` 方法，让你的 Python 智能体可以“自驱动”地学习工具用法。

---

## 💻 进阶用法示例

### 1. 构建一个简单的 OpenAI Agent 桥接

```python
import openai
from py_mcp_call import load_config_manager

manager = load_config_manager("config.json")

# 获取工具定义
tools = manager.get_llm_tools("windows-cli")

# 发送给 OpenAI
response = openai.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "查看当前目录的文件列表"}],
    tools=tools
)

# 处理 LLM 的调用请求并返回结果
if response.choices[0].message.tool_calls:
    # 这里的逻辑可以根据 tool_calls 自动分发到 manager.call_service
    pass
```

### 2. 异步调用 (Asyncio)

如果你需要同时并发调用多个服务：

```python
import asyncio
from py_mcp_call import AsyncMCPClient, load_config_manager

async def main():
    manager = load_config_manager("config.json")
    config = manager.services["windows-cli"]
    
    client = AsyncMCPClient(config)
    result = await client.call("tools/list", {})
    print(result)
    await client.close()

asyncio.run(main())
```

---

## 🛠️ 常见问题排查

### 1. 为什么我的调用一直超时？
- 检查 `config.json` 中的 `timeout` 设置。
- 确保 `command` 字段指向的是正确的路径。在 Windows 上，建议使用 `npx.cmd` 的完整路径。

### 2. 如何看到 MCP Server 的原始报错？
- 查看控制台输出。优化后的版本会捕获 stderr 并在调用失败时将错误信息包含在返回的 `error` 字段中。

### 3. 为什么我的 LLM 无法识别某些工具？
- 运行 `manager.get_llm_tools(..., format="openai")` 并打印结果，检查 Schema 是否正确包含了 `description` 和 `inputSchema`。

---

## 📄 资源清理建议

**重要**：由于使用了持久化进程，请务必在程序退出前调用 `manager.close_all()`，否则可能会留下僵尸进程。

```python
try:
    # 你的业务逻辑
    pass
finally:
    manager.close_all()
```
