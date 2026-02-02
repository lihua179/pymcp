"""
MCP配置文件支持
"""

import json
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from .client import MCPServiceConfig, MCPServiceManager

@dataclass
class MCPConfigFile:
    """MCP配置文件数据结构"""
    mcpServers: Dict[str, Dict[str, Any]] = field(default_factory=dict)

class MCPConfigLoader:
    """MCP配置文件加载器"""

    def __init__(self):
        self.supported_formats = [".json", ".yaml", ".yml"]

    def load_config(self, config_path: str) -> MCPConfigFile:
        """
        加载MCP配置文件
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

        file_ext = os.path.splitext(config_path)[1].lower()

        if file_ext == ".json":
            return self._load_json_config(config_path)
        elif file_ext in [".yaml", ".yml"]:
            return self._load_yaml_config(config_path)
        else:
            raise ValueError(f"不支持的配置文件格式: {file_ext}")

    def _load_json_config(self, config_path: str) -> MCPConfigFile:
        """加载JSON格式配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)

        config_file = MCPConfigFile()
        if "mcpServers" in config_data:
            config_file.mcpServers = config_data["mcpServers"]
        elif "mcp_servers" in config_data:
            config_file.mcpServers = config_data["mcp_servers"]

        return config_file

    def _load_yaml_config(self, config_path: str) -> MCPConfigFile:
        """加载YAML格式配置文件"""
        try:
            import yaml
        except ImportError:
            raise ImportError("需要安装PyYAML库来支持YAML格式配置文件: pip install PyYAML")

        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)

        config_file = MCPConfigFile()
        if "mcpServers" in config_data:
            config_file.mcpServers = config_data["mcpServers"]
        elif "mcp_servers" in config_data:
            config_file.mcpServers = config_data["mcp_servers"]

        return config_file

    def config_to_service_configs(self, config_file: MCPConfigFile) -> List[MCPServiceConfig]:
        """将配置文件转换为MCPServiceConfig列表"""
        service_configs = []

        for service_name, service_config in config_file.mcpServers.items():
            try:
                service_type = service_config.get("type", "stdio")
                config_dict = {
                    "name": service_name,
                    "type": service_type,
                    "timeout": service_config.get("timeout", 30)
                }

                if service_type == "stdio":
                    config_dict.update({
                        "command": service_config.get("command"),
                        "args": service_config.get("args", []),
                        "env": service_config.get("env", {})
                    })
                elif service_type == "http":
                    config_dict.update({
                        "url": service_config.get("url"),
                        "headers": service_config.get("headers", {})
                    })

                service_config_obj = MCPServiceConfig(**config_dict)
                service_configs.append(service_config_obj)

            except Exception as e:
                print(f"解析服务 {service_name} 配置时出错: {e}")
                continue

        return service_configs

class MCPConfigManager(MCPServiceManager):
    """支持配置文件的MCP服务管理器 - 增强版"""

    def __init__(self):
        super().__init__()
        self.config_loader = MCPConfigLoader()
        self.auto_approve_tools = {}

    def load_from_config_file(self, config_path: str) -> int:
        """从配置文件加载所有MCP服务"""
        config_file = self.config_loader.load_config(config_path)
        service_configs = self.config_loader.config_to_service_configs(config_file)

        loaded_count = 0
        for service_config in service_configs:
            try:
                self.register_service(service_config)
                if service_config.name in config_file.mcpServers:
                    service_data = config_file.mcpServers[service_config.name]
                    auto_approve = service_data.get("autoApprove", [])
                    if auto_approve:
                        self.auto_approve_tools[service_config.name] = auto_approve
                loaded_count += 1
            except Exception as e:
                print(f"注册服务 {service_config.name} 时出错: {e}")
                continue

        return loaded_count

    def get_llm_tools(self, service_name: str, format: str = "openai") -> List[Dict[str, Any]]:
        """
        获取服务的LLM工具描述，自动完成从协议到 Schema 的转换
        """
        from .adapter import LLMAdapter
        
        # 获取工具列表 (利用持久连接，此处极快)
        response = self.call_service(service_name, "tools/list", {})
        if "error" in response:
            return []
            
        mcp_tools = response.get("result", {}).get("tools", [])
        
        if format.lower() == "openai":
            return LLMAdapter.to_openai_tools(mcp_tools)
        elif format.lower() == "anthropic":
            return LLMAdapter.to_anthropic_tools(mcp_tools)
        else:
            return mcp_tools

    def is_tool_auto_approved(self, service_name: str, tool_name: str) -> bool:
        auto_approve_list = self.auto_approve_tools.get(service_name, [])
        return tool_name in auto_approve_list

    def create_config_template(self, config_path: str, format: str = "json") -> None:
        template_config = {
            "mcpServers": {
                "example-service": {
                    "command": "npx",
                    "args": ["-y", "@example/mcp-server"],
                    "type": "stdio",
                    "timeout": 60,
                    "env": {"API_KEY": "your-api-key-here"},
                    "autoApprove": ["tool1", "tool2"]
                }
            }
        }

        if format.lower() == "json":
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(template_config, f, ensure_ascii=False, indent=2)
        elif format.lower() in ["yaml", "yml"]:
            import yaml
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(template_config, f, default_flow_style=False, allow_unicode=True)

def load_config_manager(config_path: str) -> MCPConfigManager:
    manager = MCPConfigManager()
    manager.load_from_config_file(config_path)
    return manager

# 导出
__all__ = [
    "MCPConfigFile",
    "MCPConfigLoader",
    "MCPConfigManager",
    "load_config_manager"
]
