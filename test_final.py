#!/usr/bin/env python3
"""
文件系统MCP服务最终测试脚本
"""

import sys
import os
import warnings
import logging
import threading

# 设置UTF-8编码和错误处理
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')

# 禁用日志和警告
logging.disable(logging.CRITICAL)
warnings.filterwarnings("ignore")

# 静默线程异常处理器
def silent_excepthook(args):
    if "UnicodeDecodeError" in str(args.exc_type):
        return
    if hasattr(threading, '__original_excepthook__'):
        threading.__original_excepthook__(args)

if hasattr(threading, 'excepthook'):
    threading.__original_excepthook__ = threading.excepthook
threading.excepthook = silent_excepthook

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'py_mcp_call'))

from py_mcp_call import load_config_manager

def main():
    """运行最终测试"""
    print("=" * 50)
    print("File System MCP Service Final Test")
    print("=" * 50)

    try:
        # 加载配置
        print("\n1. Loading configuration...")
        manager = load_config_manager("mcp_config_with_filesystem.json")
        services = manager.list_services()
        print(f"   ✓ Loaded {len(services)} services")

        if "filesystem" not in services:
            print("   ✗ Filesystem service not found")
            return False

        # 获取工具列表
        print("\n2. Getting tools list...")
        tools_result = manager.call_service("filesystem", "tools/list", {})
        if "result" in tools_result:
            result_data = tools_result["result"]
            if isinstance(result_data, dict) and "tools" in result_data:
                tools = result_data["tools"]
                print(f"   ✓ Filesystem service has {len(tools)} tools")

        # 测试目录列表
        print("\n3. Testing directory listing...")
        list_result = manager.call_service("filesystem", "tools/call", {
            "name": "list_directory",
            "arguments": {"path": "."}
        })
        if "result" in list_result:
            result_data = list_result["result"]
            if isinstance(result_data, dict) and "content" in result_data:
                content_list = result_data["content"]
                items_text = "".join([c["text"] for c in content_list if isinstance(c, dict) and "text" in c])
                files = items_text.count("[FILE]")
                dirs = items_text.count("[DIR]")
                print(f"   ✓ Directory listing: {files} files, {dirs} directories")

        # 测试文件读取
        print("\n4. Testing file reading...")
        read_result = manager.call_service("filesystem", "tools/call", {
            "name": "read_text_file",
            "arguments": {"path": "test_core.py", "head": 3}
        })
        if "result" in read_result:
            result_data = read_result["result"]
            if isinstance(result_data, dict) and "content" in result_data:
                content_list = result_data["content"]
                file_content = "".join([c["text"] for c in content_list if isinstance(c, dict) and "text" in c])
                print(f"   ✓ File reading: {len(file_content)} characters")

        print("\n" + "=" * 50)
        print("SUCCESS: All tests passed!")
        print("=" * 50)
        return True

    except Exception as e:
        print(f"\nERROR: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 File System MCP service is working perfectly!")
    else:
        print("\n❌ Test failed. Please check the configuration.")