"""
Python MCP Client Package
用于调用npm部署的MCP服务的Python包
"""

from .client import MCPClient, MCPServiceConfig, MCPServiceManager
from .services import get_predefined_services, create_service_manager_with_defaults
from .config import MCPConfigManager, MCPConfigLoader, load_config_manager

__version__ = "1.0.0"
__author__ = "MCP Integration Team"

__all__ = [
    "MCPClient",
    "MCPServiceConfig",
    "MCPServiceManager",
    "MCPConfigManager",
    "MCPConfigLoader",
    "load_config_manager",
    "get_predefined_services",
    "create_service_manager_with_defaults"
]