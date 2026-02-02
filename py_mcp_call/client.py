"""
MCP客户端核心实现 - 优化版
支持持久化进程、增强错误处理、异步调用
"""

import json
import subprocess
import sys
import os
import time
import logging
import asyncio
from typing import Dict, Any, Optional, List, Union, Iterator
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
    """MCP客户端实现 (同步版) - 支持持久化进程"""

    def __init__(self, config: MCPServiceConfig):
        self.config = config
        self.process = None
        self._last_id = 0

    def _get_next_id(self) -> int:
        self._last_id += 1
        return self._last_id

    def _ensure_process(self):
        """确保stdio进程正在运行"""
        if self.config.type != "stdio":
            return

        if self.process and self.process.poll() is None:
            return

        # 启动新进程
        env = {**dict(os.environ), **(self.config.env or {})}
        
        # 自动检测命令路径 (针对 Windows 的 npx 优化)
        command = self.config.command
        if sys.platform == "win32" and command == "npx":
            # 尝试查找 npx.cmd
            from shutil import which
            command = which("npx") or "npx.cmd"

        cmd = [command] + (self.config.args or [])
        logger.debug(f"Starting MCP service {self.config.name}: {' '.join(cmd)}")
        
        try:
            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,  # Line buffered
                env=env
            )
        except FileNotFoundError:
            raise FileNotFoundError(f"找不到命令: {command}. 请检查 Node.js 环境或路径配置。")

    def call(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """统一的调用接口"""
        if self.config.type == "http":
            return self._call_http(method, params)
        else:
            return self._call_stdio(method, params)

    def _call_stdio(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """stdio方式调用，支持持久连接和非JSON过滤"""
        try:
            self._ensure_process()
            request_id = self._get_next_id()
            request = {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": method,
                "params": params or {}
            }

            request_json = json.dumps(request, ensure_ascii=False) + "\n"
            self.process.stdin.write(request_json)
            self.process.stdin.flush()

            # 读取响应，直到找到匹配ID的响应或超时
            start_time = time.time()
            while True:
                if time.time() - start_time > self.config.timeout:
                    return {"error": "Timeout waiting for service response"}

                line = self.process.stdout.readline()
                if not line:
                    # 检查进程是否崩溃
                    if self.process.poll() is not None:
                        stderr_output = self.process.stderr.read()
                        return {"error": f"Service process exited: {stderr_output.strip()}"}
                    continue

                try:
                    response = json.loads(line.strip())
                    if isinstance(response, dict) and response.get("id") == request_id:
                        return response
                except json.JSONDecodeError:
                    # 忽略非JSON输出（可能是服务的调试日志）
                    continue

        except Exception as e:
            logger.error(f"Service call failed: {e}")
            return {"error": str(e)}

    def _call_http(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """HTTP方式调用"""
        try:
            import requests
            request = {
                "jsonrpc": "2.0", 
                "id": self._get_next_id(), 
                "method": method, 
                "params": params or {}
            }
            headers = {
                "Content-Type": "application/json", 
                "Accept": "application/json",
                **(self.config.headers or {})
            }
            response = requests.post(
                self.config.url, 
                json=request, 
                headers=headers, 
                timeout=self.config.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def close(self):
        """关闭客户端并清理资源"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=2)
            except:
                if self.process:
                    self.process.kill()
            finally:
                self.process = None


class AsyncMCPClient:
    """MCP客户端实现 (异步版)"""

    def __init__(self, config: MCPServiceConfig):
        self.config = config
        self.process = None
        self._last_id = 0

    async def _ensure_process(self):
        if self.config.type != "stdio":
            return

        if self.process and self.process.returncode is None:
            return

        command = self.config.command
        if sys.platform == "win32" and command == "npx":
            from shutil import which
            command = which("npx") or "npx.cmd"

        cmd = [command] + (self.config.args or [])
        env = {**dict(os.environ), **(self.config.env or {})}
        
        self.process = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env
        )

    async def call(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        if self.config.type == "http":
            return await self._call_http(method, params)
        
        await self._ensure_process()
        request_id = self._last_id = self._last_id + 1
        request = {
            "jsonrpc": "2.0", 
            "id": request_id, 
            "method": method, 
            "params": params or {}
        }
        
        self.process.stdin.write((json.dumps(request, ensure_ascii=False) + "\n").encode())
        await self.process.stdin.drain()

        try:
            # Python 3.9 兼容性：使用 asyncio.wait_for 代替 asyncio.timeout
            response_data = await asyncio.wait_for(self._read_matching_response(request_id), timeout=self.config.timeout)
            return response_data
        except asyncio.TimeoutError:
            return {"error": "Timeout"}
        
        return {"error": "No response"}

    async def _read_matching_response(self, request_id: int) -> Dict[str, Any]:
        """异步读取直到找到匹配 ID 的响应"""
        while True:
            line = await self.process.stdout.readline()
            if not line:
                break
            try:
                response = json.loads(line.decode().strip())
                if isinstance(response, dict) and response.get("id") == request_id:
                    return response
            except:
                continue
        return {"error": "Connection closed"}

    async def _call_http(self, method: str, params: Optional[Dict] = None):
        try:
            import aiohttp
            request = {
                "jsonrpc": "2.0", 
                "id": 1, 
                "method": method, 
                "params": params or {}
            }
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.config.url, 
                    json=request, 
                    timeout=self.config.timeout
                ) as resp:
                    return await resp.json()
        except Exception as e:
            return {"error": str(e)}

    async def close(self):
        if self.process:
            try:
                self.process.terminate()
                await self.process.wait()
            except:
                pass
            finally:
                self.process = None


class MCPServiceManager:
    """MCP服务管理器 - 优化版，支持持久连接管理"""

    def __init__(self):
        self.services = {}
        self._clients = {}  # 缓存持久客户端

    def register_service(self, config: MCPServiceConfig):
        self.services[config.name] = config
        logger.info(f"Registered MCP service: {config.name}")

    def get_client(self, service_name: str, persistent: bool = True) -> Optional[MCPClient]:
        if service_name not in self.services:
            return None
        
        if persistent:
            if service_name not in self._clients:
                self._clients[service_name] = MCPClient(self.services[service_name])
            return self._clients[service_name]
        
        return MCPClient(self.services[service_name])

    def call_service(self, service_name: str, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        client = self.get_client(service_name, persistent=True)
        if not client:
            return {"error": f"Service not found: {service_name}"}
        return client.call(method, params)

    def list_services(self) -> List[str]:
        return list(self.services.keys())

    def close_all(self):
        """关闭所有持久化的服务连接"""
        for client in self._clients.values():
            client.close()
        self._clients.clear()
