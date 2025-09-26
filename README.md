# py-mcp-call 开箱即用包

一个强大的 Python 包，用于与 Model Context Protocol (MCP) 服务进行交互。支持 npm 部署的任意 MCP 服务。

## ✨ 主要特性

- 🚀 **即插即用**: 支持 npm 生态系统中的所有 MCP 服务
- 🎯 **简单易用**: Pythonic API 设计，几行代码即可使用
- 🔧 **功能完整**: 支持工具调用、资源访问、提示词等所有 MCP 功能
- 🛡️ **稳定可靠**: 内置错误处理和重试机制
- 📚 **文档齐全**: 详细的文档和示例代码

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 MCP 服务

复制配置模板并修改：

```bash
cp config_template.json my_config.json
```

### 3. 开始使用

```python
from py_mcp_call import load_config_manager

# 加载配置
manager = load_config_manager("my_config.json")

# 列出所有服务
services = manager.list_services()
print(f"可用服务: {services}")

# 调用服务工具
result = manager.call_service("filesystem", "tools/call", {
    "name": "list_directory",
    "arguments": {"path": "."}
})
print(f"目录内容: {result}")
```

## 📦 支持的 MCP 服务

### 官方服务

| 服务名 | npm 包 | 功能描述 |
|--------|--------|----------|
| filesystem | `@modelcontextprotocol/server-filesystem` | 文件系统操作 |
| brave-search | `@modelcontextprotocol/server-brave-search` | Brave 搜索 |
| github | `@modelcontextprotocol/server-github` | GitHub 集成 |
| postgres | `@modelcontextprotocol/server-postgres` | PostgreSQL 数据库 |
| sqlite | `@modelcontextprotocol/server-sqlite` | SQLite 数据库 |

### 第三方服务

| 服务名 | npm 包 | 功能描述 |
|--------|--------|----------|
| windows-cli | `@simonb97/server-win-cli` | Windows 命令行 |
| chrome-devtools | `chrome-devtools-mcp` | Chrome 开发者工具 |
| zai-mcp | `@z_ai/mcp-server` | AI 服务 |

## 🔧 配置说明

### 基础配置格式

```json
{
  "mcpServers": {
    "service-name": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": [
        "-y",
        "npm-package-name",
        "additional-args"
      ],
      "type": "stdio",
      "timeout": 60,
      "autoApprove": ["tool1", "tool2"]
    }
  }
}
```

### 完整配置示例

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\path\\to\\allowed\\directory"
      ],
      "type": "stdio",
      "timeout": 60,
      "autoApprove": [
        "read_file",
        "write_file",
        "list_directory"
      ]
    },
    "windows-cli": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": ["-y", "@simonb97/server-win-cli"],
      "type": "stdio",
      "timeout": 30,
      "autoApprove": ["access_mcp_resource"]
    }
  }
}
```

## 📖 API 文档

### ConfigManager 类

#### `load_config_manager(config_path: str) -> ConfigManager`

加载配置文件并创建管理器实例。

**参数:**
- `config_path`: 配置文件路径

**返回:**
- `ConfigManager` 实例

#### `list_services() -> List[str]`

列出所有可用的 MCP 服务。

**返回:**
- 服务名称列表

#### `call_service(service_name: str, method: str, arguments: dict) -> dict`

调用 MCP 服务的方法。

**参数:**
- `service_name`: 服务名称
- `method`: 方法名称（如 "tools/call", "resources/list"）
- `arguments`: 方法参数

**返回:**
- 服务响应结果

### 常用方法调用

#### 工具调用

```python
# 列出工具
tools = manager.call_service("filesystem", "tools/list", {})

# 调用工具
result = manager.call_service("filesystem", "tools/call", {
    "name": "read_file",
    "arguments": {"path": "example.txt"}
})
```

#### 资源访问

```python
# 列出资源
resources = manager.call_service("filesystem", "resources/list", {})

# 读取资源
resource = manager.call_service("filesystem", "resources/read", {
    "uri": "file:///example.txt"
})
```

#### 提示词

```python
# 列出提示词
prompts = manager.call_service("service", "prompts/list", {})

# 获取提示词
prompt = manager.call_service("service", "prompts/get", {
    "name": "prompt_name",
    "arguments": {"param": "value"}
})
```

## 🧪 测试和示例

### 运行测试

```bash
# 基础功能测试
python test_final.py

# 文件系统服务测试
python test_filesystem.py

# 示例脚本
python examples/create_simple_test.py
python examples/create_chinese_test.py
```

### 示例代码

#### 文件操作示例

```python
from py_mcp_call import load_config_manager

manager = load_config_manager("config_template.json")

# 创建文件
result = manager.call_service("filesystem", "tools/call", {
    "name": "write_file",
    "arguments": {
        "path": "test.txt",
        "content": "Hello, World!"
    }
})

# 读取文件
result = manager.call_service("filesystem", "tools/call", {
    "name": "read_file",
    "arguments": {"path": "test.txt"}
})

# 列出目录
result = manager.call_service("filesystem", "tools/call", {
    "name": "list_directory",
    "arguments": {"path": "."}
})
```

#### Windows 命令行示例

```python
# 执行 PowerShell 命令
result = manager.call_service("windows-cli", "tools/call", {
    "name": "execute_command",
    "arguments": {
        "shell": "powershell",
        "command": "Get-Process"
    }
})

# 执行 CMD 命令
result = manager.call_service("windows-cli", "tools/call", {
    "name": "execute_command",
    "arguments": {
        "shell": "cmd",
        "command": "dir"
    }
})
```

## 🔍 故障排除

### 常见问题

1. **服务启动失败**
   - 检查 Node.js 和 npm 是否正确安装
   - 确认 npx 命令路径是否正确
   - 验证 MCP 服务包是否正确安装

2. **权限错误**
   - 检查 `autoApprove` 配置是否包含所需权限
   - 确认文件系统服务的访问路径是否正确

3. **编码问题**
   - 使用 UTF-8 编码处理中文内容
   - 避免在输出中使用特殊字符

4. **超时问题**
   - 增加 `timeout` 配置值
   - 检查网络连接（对于在线服务）

### 调试技巧

```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 检查服务状态
services = manager.list_services()
print(f"可用服务: {services}")

# 测试服务连接
try:
    result = manager.call_service("service", "tools/list", {})
    print(f"服务响应: {result}")
except Exception as e:
    print(f"服务错误: {e}")
```

## 🤝 贡献

欢迎提交问题和功能请求！

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 📄 许可证

MIT License

## 🔗 相关链接

- [MCP 官方文档](https://modelcontextprotocol.io/)
- [npm MCP 服务列表](https://www.npmjs.com/search?q=keywords:mcp)
- [Node.js 安装](https://nodejs.org/)

## 📞 支持

如有问题，请通过以下方式获取帮助：

- 创建 GitHub Issue
- 查看文档和示例
- 检查故障排除指南

---

**注意**: 本项目需要在系统上安装 Node.js 和 npm 才能使用基于 npm 的 MCP 服务。