"""
MCP客户端核心实现
"""

import json
import subprocess
import sys
import os
import time
import logging
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class MCPServiceConfig:
    """MCP服务配置"""
    name: str
    type: str  # "stdio" or "http"
    command: Optional[str] = None
    args: Optional[List[str]] = field(default_factory=list)
    url: Optional[str] = None
    headers: Optional[Dict[str, str]] = field(default_factory=dict)
    env: Optional[Dict[str, str]] = field(default_factory=dict)
    timeout: int = 30


class MCPClient:
    """MCP客户端实现"""

    def __init__(self, config: MCPServiceConfig):
        """
        初始化MCP客户端

        Args:
            config: MCP服务配置
        """
        self.config = config
        self.process = None
        self._session = None

    def call(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        统一的MCP调用接口

        Args:
            method: MCP方法名
            params: 调用参数

        Returns:
            MCP响应结果
        """
        if self.config.type == "http":
            return self._call_http(method, params)
        else:
            return self._call_stdio(method, params)

    def _call_stdio(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """stdio方式调用MCP服务"""
        try:
            request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params or {}
            }

            env = {**dict(os.environ), **(self.config.env or {})}

            if not self.config.command or not self.config.args:
                return {"error": "Missing command or args for stdio service"}

            cmd = [self.config.command] + self.config.args
            logger.debug(f"Executing: {' '.join(cmd[:3])}...")

            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env
            )

            request_json = json.dumps(request, ensure_ascii=False) + "\n"
            stdout, stderr = self.process.communicate(
                input=request_json,
                timeout=self.config.timeout
            )

            if stderr:
                logger.debug(f"Service stderr: {stderr}")

            if stdout and stdout.strip():
                try:
                    response = json.loads(stdout.strip())
                    return response
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error: {e}")
                    return {"raw_output": stdout}
            else:
                return {"error": "No response from service"}

        except subprocess.TimeoutExpired:
            logger.error("Service timeout")
            return {"error": "Service timeout"}
        except FileNotFoundError:
            logger.error(f"Command not found: {self.config.command}")
            return {"error": f"Command not found: {self.config.command}"}
        except Exception as e:
            logger.error(f"Service call failed: {e}")
            return {"error": str(e)}
        finally:
            self._cleanup_process()

    def _call_http(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """HTTP方式调用MCP服务"""
        try:
            import requests

            if not self.config.url:
                return {"error": "Missing URL for HTTP service"}

            request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params or {}
            }

            headers = self.config.headers or {"Content-Type": "application/json"}
            # 为MCP HTTP服务添加必要的Accept头
            if "Accept" not in headers:
                headers["Accept"] = "application/json, text/event-stream"

            logger.debug(f"Calling HTTP MCP service: {self.config.url}")

            response = requests.post(
                self.config.url,
                json=request,
                headers=headers,
                timeout=self.config.timeout
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "error": f"HTTP {response.status_code}",
                    "status_code": response.status_code,
                    "response": response.text
                }

        except ImportError:
            logger.error("requests library not available")
            return {"error": "requests library not available, please install: pip install requests"}
        except Exception as e:
            logger.error(f"HTTP call failed: {e}")
            return {"error": str(e)}

    def _cleanup_process(self):
        """清理进程资源"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except:
                try:
                    self.process.kill()
                except:
                    pass
            finally:
                self.process = None

    def close(self):
        """关闭客户端并清理资源"""
        self._cleanup_process()


class MCPServiceManager:
    """MCP服务管理器"""

    def __init__(self):
        self.services = {}

    def register_service(self, config: MCPServiceConfig):
        """
        注册MCP服务

        Args:
            config: MCP服务配置
        """
        self.services[config.name] = config
        logger.info(f"Registered MCP service: {config.name}")

    def unregister_service(self, service_name: str):
        """
        注销MCP服务

        Args:
            service_name: 服务名称
        """
        if service_name in self.services:
            del self.services[service_name]
            logger.info(f"Unregistered MCP service: {service_name}")

    def get_client(self, service_name: str) -> Optional[MCPClient]:
        """
        获取MCP客户端

        Args:
            service_name: 服务名称

        Returns:
            MCP客户端实例或None
        """
        if service_name not in self.services:
            logger.error(f"Service not found: {service_name}")
            return None

        return MCPClient(self.services[service_name])

    def call_service(self, service_name: str, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        调用指定服务

        Args:
            service_name: 服务名称
            method: MCP方法名
            params: 调用参数

        Returns:
            MCP响应结果
        """
        client = self.get_client(service_name)
        if not client:
            return {"error": f"Service not found: {service_name}"}

        try:
            result = client.call(method, params)
            return result
        finally:
            client.close()

    def list_services(self) -> List[str]:
        """
        列出所有已注册的服务

        Returns:
            服务名称列表
        """
        return list(self.services.keys())

    def get_service_info(self, service_name: str) -> Optional[Dict[str, Any]]:
        """
        获取服务信息

        Args:
            service_name: 服务名称

        Returns:
            服务信息字典
        """
        if service_name not in self.services:
            return None

        config = self.services[service_name]
        return {
            "name": config.name,
            "type": config.type,
            "command": config.command,
            "args": config.args,
            "url": config.url,
            "timeout": config.timeout
        }