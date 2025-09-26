# py-mcp-call 使用指南

## 🚀 快速开始

### 环境要求

- Python 3.7+
- Node.js (用于 npm MCP 服务)
- npm (通常随 Node.js 安装)

### 安装步骤

1. **克隆或下载项目**
```bash
git clone <repository-url>
cd pymcp
```

2. **安装 Python 依赖**
```bash
pip install -r requirements.txt
```

3. **验证安装**
```bash
python test_final.py
```

## 📋 配置指南

### 第一个配置文件

创建一个简单的配置文件 `my_config.json`：

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "."
      ],
      "type": "stdio",
      "timeout": 60,
      "autoApprove": [
        "read_file",
        "write_file",
        "list_directory"
      ]
    }
  }
}
```

### 支持的服务配置

#### 文件系统服务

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
        "list_directory",
        "get_file_info"
      ]
    }
  }
}
```

#### Windows 命令行服务

```json
{
  "mcpServers": {
    "windows-cli": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": ["-y", "@simonb97/server-win-cli"],
      "type": "stdio",
      "timeout": 30,
      "autoApprove": [
        "execute_command",
        "access_mcp_resource"
      ]
    }
  }
}
```

#### Chrome 开发者工具

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": ["chrome-devtools-mcp@latest"],
      "type": "stdio",
      "timeout": 30,
      "autoApprove": [
        "start_browser",
        "take_screenshot",
        "navigate_page"
      ]
    }
  }
}
```

## 💻 使用示例

### 基础使用

```python
from py_mcp_call import load_config_manager

# 1. 加载配置
manager = load_config_manager("my_config.json")

# 2. 查看可用服务
services = manager.list_services()
print(f"可用服务: {services}")

# 3. 调用服务
if "filesystem" in services:
    # 列出目录
    result = manager.call_service("filesystem", "tools/call", {
        "name": "list_directory",
        "arguments": {"path": "."}
    })
    print(f"目录内容: {result}")
```

### 文件操作示例

```python
from py_mcp_call import load_config_manager

manager = load_config_manager("my_config.json")

# 创建文件
create_result = manager.call_service("filesystem", "tools/call", {
    "name": "write_file",
    "arguments": {
        "path": "example.txt",
        "content": "Hello, World!\nThis is a test file."
    }
})

# 读取文件
read_result = manager.call_service("filesystem", "tools/call", {
    "name": "read_file",
    "arguments": {"path": "example.txt"}
})

# 获取文件信息
info_result = manager.call_service("filesystem", "tools/call", {
    "name": "get_file_info",
    "arguments": {"path": "example.txt"}
})
```

### Windows 命令行示例

```python
from py_mcp_call import load_config_manager

manager = load_config_manager("my_config.json")

# 执行 PowerShell 命令
ps_result = manager.call_service("windows-cli", "tools/call", {
    "name": "execute_command",
    "arguments": {
        "shell": "powershell",
        "command": "Get-Process | Select-Object -First 5"
    }
})

# 执行 CMD 命令
cmd_result = manager.call_service("windows-cli", "tools/call", {
    "name": "execute_command",
    "arguments": {
        "shell": "cmd",
        "command": "dir /b"
    }
})
```

### 错误处理示例

```python
from py_mcp_call import load_config_manager
import json

manager = load_config_manager("my_config.json")

def safe_call_service(service_name, method, arguments):
    try:
        result = manager.call_service(service_name, method, arguments)

        # 检查是否有错误
        if "error" in result:
            print(f"服务错误: {result['error']}")
            return None

        # 检查结果格式
        if "result" in result:
            return result["result"]
        else:
            print(f" unexpected result format: {result}")
            return None

    except Exception as e:
        print(f"调用服务时出错: {e}")
        return None

# 使用示例
result = safe_call_service("filesystem", "tools/call", {
    "name": "list_directory",
    "arguments": {"path": "."}
})

if result:
    print("操作成功!")
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
```

## 🧪 测试指南

### 运行测试

```bash
# 完整功能测试
python test_final.py

# 文件系统服务专项测试
python test_filesystem.py

# 示例脚本测试
python examples/create_simple_test.py
python examples/create_chinese_test.py
```

### 自定义测试

```python
from py_mcp_call import load_config_manager
import os

def test_filesystem_operations():
    """测试文件系统操作"""
    manager = load_config_manager("config_template.json")

    # 测试文件创建
    test_content = "这是一个测试文件\nCreated by py-mcp-call"
    create_result = manager.call_service("filesystem", "tools/call", {
        "name": "write_file",
        "arguments": {
            "path": "test_output.txt",
            "content": test_content
        }
    })

    # 测试文件读取
    read_result = manager.call_service("filesystem", "tools/call", {
        "name": "read_file",
        "arguments": {"path": "test_output.txt"}
    })

    # 清理测试文件
    cleanup_result = manager.call_service("filesystem", "tools/call", {
        "name": "write_file",
        "arguments": {
            "path": "test_output.txt",
            "content": ""
        }
    })

    print("文件系统操作测试完成")

if __name__ == "__main__":
    test_filesystem_operations()
```

## 🔍 高级用法

### 动态服务发现

```python
from py_mcp_call import load_config_manager

manager = load_config_manager("my_config.json")

# 获取所有服务的工具列表
for service_name in manager.list_services():
    try:
        tools_result = manager.call_service(service_name, "tools/list", {})
        if "result" in tools_result and "tools" in tools_result["result"]:
            tools = tools_result["result"]["tools"]
            print(f"服务 '{service_name}' 提供的工具:")
            for tool in tools:
                print(f"  - {tool.get('name', 'Unknown')}: {tool.get('description', 'No description')}")
    except Exception as e:
        print(f"无法获取服务 '{service_name}' 的工具列表: {e}")
```

### 批量操作

```python
from py_mcp_call import load_config_manager

manager = load_config_manager("my_config.json")

def batch_file_operations():
    """批量文件操作示例"""
    operations = [
        {
            "name": "write_file",
            "arguments": {
                "path": f"file_{i}.txt",
                "content": f"File {i} content"
            }
        }
        for i in range(5)
    ]

    results = []
    for op in operations:
        try:
            result = manager.call_service("filesystem", "tools/call", op)
            results.append({"operation": op, "result": result})
        except Exception as e:
            results.append({"operation": op, "error": str(e)})

    return results

# 执行批量操作
batch_results = batch_file_operations()
for i, result in enumerate(batch_results, 1):
    print(f"操作 {i}: {'成功' if 'result' in result else '失败'}")
```

### 服务健康检查

```python
from py_mcp_call import load_config_manager
import time

def check_service_health(manager, service_name, timeout=10):
    """检查服务健康状态"""
    try:
        start_time = time.time()
        result = manager.call_service(service_name, "tools/list", {})
        end_time = time.time()

        if "result" in result:
            return {
                "status": "healthy",
                "response_time": end_time - start_time,
                "tools_count": len(result["result"].get("tools", []))
            }
        else:
            return {"status": "unhealthy", "reason": "Invalid response format"}
    except Exception as e:
        return {"status": "unhealthy", "reason": str(e)}

# 检查所有服务健康状态
manager = load_config_manager("my_config.json")
for service_name in manager.list_services():
    health = check_service_health(manager, service_name)
    print(f"服务 '{service_name}': {health['status']}")
    if health['status'] == 'healthy':
        print(f"  - 响应时间: {health['response_time']:.2f}s")
        print(f"  - 工具数量: {health['tools_count']}")
```

## 🛠️ 故障排除

### 常见问题及解决方案

#### 1. "npx command not found"

**问题**: 系统找不到 npx 命令

**解决方案**:
```bash
# 检查 Node.js 安装
node --version
npm --version

# 如果未安装，下载安装 Node.js
# https://nodejs.org/
```

#### 2. "Service not found"

**问题**: 配置的服务无法加载

**解决方案**:
```json
// 确保配置格式正确
{
  "mcpServers": {
    "service-name": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": ["-y", "npm-package-name"],
      "type": "stdio"
    }
  }
}
```

#### 3. "Access denied"

**问题**: 文件系统服务访问被拒绝

**解决方案**:
```json
// 添加正确的目录路径和权限
{
  "mcpServers": {
    "filesystem": {
      "command": "C:\\ai\\nodejs\\npx.cmd",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\path\\to\\allowed\\directory"
      ],
      "autoApprove": [
        "read_file",
        "write_file",
        "list_directory"
      ]
    }
  }
}
```

#### 4. 编码问题

**问题**: 中文内容显示乱码

**解决方案**:
```python
# 在脚本开头添加编码设置
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
```

### 调试模式

```python
import logging

# 启用详细日志
logging.basicConfig(level=logging.DEBUG)

# 创建管理器时启用调试
from py_mcp_call import load_config_manager
manager = load_config_manager("my_config.json", debug=True)
```

## 📚 最佳实践

### 1. 配置管理

```python
# 使用环境变量
import os

config_path = os.getenv('MCP_CONFIG_PATH', 'default_config.json')
manager = load_config_manager(config_path)
```

### 2. 错误处理

```python
from py_mcp_call import MCPCallError

try:
    result = manager.call_service("filesystem", "tools/call", {
        "name": "read_file",
        "arguments": {"path": "example.txt"}
    })
except MCPCallError as e:
    print(f"MCP调用错误: {e}")
except Exception as e:
    print(f"未知错误: {e}")
```

### 3. 性能优化

```python
# 重用管理器实例
manager = load_config_manager("my_config.json")

# 批量操作减少连接开销
def batch_process(operations):
    with manager:
        results = []
        for op in operations:
            result = manager.call_service(op["service"], op["method"], op["arguments"])
            results.append(result)
        return results
```

---

现在你已经掌握了 py-mcp-call 的使用方法！开始探索 MCP 服务的强大功能吧！