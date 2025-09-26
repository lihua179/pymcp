"""
MCP客户端工具函数
"""

import json
import os
from typing import Dict, Any, Optional, List
from .client import MCPServiceConfig, MCPServiceManager


def load_config_from_file(config_path: str) -> Dict[str, Any]:
    """
    从JSON文件加载配置

    Args:
        config_path: 配置文件路径

    Returns:
        配置字典
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        raise Exception(f"Failed to load config from {config_path}: {e}")


def save_config_to_file(config: Dict[str, Any], config_path: str):
    """
    保存配置到JSON文件

    Args:
        config: 配置字典
        config_path: 配置文件路径
    """
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    except Exception as e:
        raise Exception(f"Failed to save config to {config_path}: {e}")


def create_config_from_dict(config_dict: Dict[str, Any]) -> MCPServiceConfig:
    """
    从字典创建MCP服务配置

    Args:
        config_dict: 配置字典

    Returns:
        MCPServiceConfig实例
    """
    return MCPServiceConfig(
        name=config_dict.get("name", "unnamed-service"),
        type=config_dict.get("type", "stdio"),
        command=config_dict.get("command"),
        args=config_dict.get("args", []),
        url=config_dict.get("url"),
        headers=config_dict.get("headers", {}),
        env=config_dict.get("env", {}),
        timeout=config_dict.get("timeout", 30)
    )


def validate_config(config: MCPServiceConfig) -> List[str]:
    """
    验证MCP服务配置

    Args:
        config: MCP服务配置

    Returns:
        错误信息列表，空列表表示验证通过
    """
    errors = []

    if not config.name:
        errors.append("Service name is required")

    if config.type not in ["stdio", "http"]:
        errors.append("Service type must be 'stdio' or 'http'")

    if config.type == "stdio":
        if not config.command:
            errors.append("Command is required for stdio service")
        if not config.args:
            errors.append("Args are required for stdio service")
    else:  # http
        if not config.url:
            errors.append("URL is required for HTTP service")

    if config.timeout <= 0:
        errors.append("Timeout must be positive")

    return errors


def create_sample_config_file(config_path: str):
    """
    创建示例配置文件

    Args:
        config_path: 配置文件路径
    """
    sample_config = {
        "services": {
            "data-analyzer": {
                "name": "data-analyzer",
                "type": "stdio",
                "command": "python",
                "args": ["data_analyzer_service.py"],
                "timeout": 30
            },
            "web-search": {
                "name": "web-search",
                "type": "http",
                "url": "https://api.example.com/mcp",
                "headers": {
                    "Authorization": "Bearer your-token",
                    "Content-Type": "application/json"
                },
                "timeout": 30
            }
        }
    }

    save_config_to_file(sample_config, config_path)


def setup_logging(level: str = "INFO", format_string: Optional[str] = None):
    """
    设置日志配置

    Args:
        level: 日志级别
        format_string: 日志格式字符串
    """
    import logging

    if format_string is None:
        format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string
    )


def check_dependencies():
    """
    检查依赖项是否安装

    Returns:
        依赖项检查结果字典
    """
    dependencies = {
        "requests": False,
        "subprocess": True,  # 内置模块
        "json": True,  # 内置模块
        "os": True,  # 内置模块
        "sys": True  # 内置模块
    }

    # 检查requests
    try:
        import requests
        dependencies["requests"] = True
    except ImportError:
        pass

    return dependencies


def print_service_info(manager: MCPServiceManager):
    """
    打印服务管理器信息

    Args:
        manager: MCP服务管理器
    """
    services = manager.list_services()
    print(f"Registered services ({len(services)}):")
    for service_name in services:
        info = manager.get_service_info(service_name)
        if info:
            print(f"  - {service_name} ({info['type']})")
            if info['type'] == 'stdio':
                print(f"    Command: {info['command']} {' '.join(info['args'][:2])}...")
            else:
                print(f"    URL: {info['url']}")
            print(f"    Timeout: {info['timeout']}s")


def create_manager_from_config_file(config_path: str) -> MCPServiceManager:
    """
    从配置文件创建MCP服务管理器

    Args:
        config_path: 配置文件路径

    Returns:
        配置好的MCPServiceManager实例
    """
    config_data = load_config_from_file(config_path)
    manager = MCPServiceManager()

    if "services" in config_data:
        for service_config_dict in config_data["services"].values():
            service_config = create_config_from_dict(service_config_dict)
            errors = validate_config(service_config)
            if errors:
                print(f"Warning: Service {service_config.name} has validation errors:")
                for error in errors:
                    print(f"  - {error}")
            else:
                manager.register_service(service_config)

    return manager