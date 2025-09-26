"""
预定义的MCP服务配置
"""

import sys
from typing import Dict
from .client import MCPServiceConfig


def get_data_analyzer_service():
    """获取数据分析服务配置"""
    return MCPServiceConfig(
        name="data-analyzer",
        type="stdio",
        command=sys.executable,
        args=["-c", """
import json, sys, statistics
def analyze(data):
    nums = [x for x in data if isinstance(x, (int, float))]
    if not nums: return {"error": "No numeric data"}
    return {
        "count": len(nums), "sum": sum(nums), "mean": statistics.mean(nums),
        "median": statistics.median(nums), "min": min(nums), "max": max(nums),
        "std_dev": statistics.stdev(nums) if len(nums) > 1 else 0,
        "range": max(nums) - min(nums)
    }
request = json.loads(sys.stdin.readline())
result = analyze(request.get("params", {}).get("data", []))
print(json.dumps({"jsonrpc": "2.0", "id": request.get("id", 1), "result": result}, ensure_ascii=False))
        """]
    )


def get_text_processor_service():
    """获取文本处理服务配置"""
    return MCPServiceConfig(
        name="text-processor",
        type="stdio",
        command=sys.executable,
        args=["-c", """
import json, sys, re
def process(text, ops):
    result = {"original": text}
    for op in ops:
        if op == "word_count": result["words"] = len(re.findall(r'\\b\\w+\\b', text))
        elif op == "sentences": result["sentences"] = len(re.split(r'[.!?]+', text))
        elif op == "uppercase": result["upper"] = text.upper()
        elif op == "lowercase": result["lower"] = text.lower()
        elif op == "reverse": result["reverse"] = text[::-1]
        elif op == "char_count": result["chars"] = len(text)
        elif op == "extract_urls":
            urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
            result["urls"] = urls
        elif op == "extract_emails":
            emails = re.findall(r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}\\b', text)
            result["emails"] = emails
    return result
request = json.loads(sys.stdin.readline())
params = request.get("params", {})
result = process(params.get("text", ""), params.get("operations", []))
print(json.dumps({"jsonrpc": "2.0", "id": request.get("id", 1), "result": result}, ensure_ascii=False))
        """]
    )


def get_file_monitor_service():
    """获取文件监控服务配置"""
    return MCPServiceConfig(
        name="file-monitor",
        type="stdio",
        command=sys.executable,
        args=["-c", """
import json, sys, os
from datetime import datetime
def scan(path):
    if not os.path.exists(path): return {"error": "Path not found"}
    files = []
    total_size = 0
    for item in os.listdir(path)[:50]:  # 限制数量
        try:
            item_path = os.path.join(path, item)
            stat = os.stat(item_path)
            files.append({
                "name": item, "size": stat.st_size,
                "is_file": os.path.isfile(item_path),
                "is_dir": os.path.isdir(item_path),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
            total_size += stat.st_size
        except: continue
    return {
        "path": path, "files": files, "count": len(files),
        "total_files": len([f for f in files if f["is_file"]]),
        "total_dirs": len([f for f in files if f["is_dir"]]),
        "total_size": total_size
    }
request = json.loads(sys.stdin.readline())
path = request.get("params", {}).get("path", ".")
result = scan(path)
print(json.dumps({"jsonrpc": "2.0", "id": request.get("id", 1), "result": result}, ensure_ascii=False))
        """]
    )


def get_http_client_service():
    """获取HTTP客户端服务配置"""
    return MCPServiceConfig(
        name="http-client",
        type="stdio",
        command=sys.executable,
        args=["-c", """
import json, sys, subprocess
def fetch(url, method="GET", headers=None, data=None):
    try:
        cmd = ["curl", "-s"]
        if method.upper() != "GET":
            cmd.extend(["-X", method])
        if headers:
            for k, v in headers.items():
                cmd.extend(["-H", f"{k}: {v}"])
        if data:
            cmd.extend(["-H", "Content-Type: application/json", "-d", json.dumps(data)])
        cmd.append(url)

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            try:
                response_data = json.loads(result.stdout)
                return {"status": "success", "data": response_data}
            except:
                return {"status": "success", "content_type": "text", "length": len(result.stdout)}
        else:
            return {"error": f"HTTP {result.returncode}", "stderr": result.stderr}
    except Exception as e:
        return {"error": str(e)}
request = json.loads(sys.stdin.readline())
params = request.get("params", {})
url = params.get("url")
result = fetch(
    url,
    params.get("method", "GET"),
    params.get("headers"),
    params.get("data")
) if url else {"error": "No URL provided"}
print(json.dumps({"jsonrpc": "2.0", "id": request.get("id", 1), "result": result}, ensure_ascii=False))
        """]
    )


def get_hash_calculator_service():
    """获取哈希计算服务配置"""
    return MCPServiceConfig(
        name="hash-calculator",
        type="stdio",
        command=sys.executable,
        args=["-c", """
import json, sys, hashlib, base64
def calculate(text, algorithm="md5"):
    if algorithm == "md5":
        return hashlib.md5(text.encode()).hexdigest()
    elif algorithm == "sha1":
        return hashlib.sha1(text.encode()).hexdigest()
    elif algorithm == "sha256":
        return hashlib.sha256(text.encode()).hexdigest()
    elif algorithm == "base64":
        return base64.b64encode(text.encode()).decode()
    else:
        return "Unsupported algorithm"
request = json.loads(sys.stdin.readline())
params = request.get("params", {})
text = params.get("text", "")
algorithm = params.get("algorithm", "md5")
result = calculate(text, algorithm)
print(json.dumps({"jsonrpc": "2.0", "id": request.get("id", 1), "result": {"hash": result, "algorithm": algorithm}}, ensure_ascii=False))
        """]
    )


def get_predefined_services() -> Dict[str, MCPServiceConfig]:
    """
    获取所有预定义的MCP服务配置

    Returns:
        服务名称到配置的映射
    """
    return {
        "data-analyzer": get_data_analyzer_service(),
        "text-processor": get_text_processor_service(),
        "file-monitor": get_file_monitor_service(),
        "http-client": get_http_client_service(),
        "hash-calculator": get_hash_calculator_service()
    }


def create_service_manager_with_defaults():
    """
    创建包含默认服务的MCP服务管理器

    Returns:
        配置好的MCPServiceManager实例
    """
    from .client import MCPServiceManager

    manager = MCPServiceManager()
    for service_config in get_predefined_services().values():
        manager.register_service(service_config)

    return manager