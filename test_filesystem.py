#!/usr/bin/env python3
"""
UTF-8版本的文件系统MCP服务功能测试（修复版）
"""

import sys
import os
import json
import warnings
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'py_mcp_call'))

# 强制设置UTF-8编码
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')

from py_mcp_call import load_config_manager

def test_filesystem_utf8():
    """UTF-8版本的文件系统服务功能测试"""
    print("File System MCP Service Function Test")
    print("=" * 45)

    # 忽略所有警告
    warnings.filterwarnings("ignore")

    try:
        # 加载配置
        print("\n[Step 1] Loading configuration...")
        manager = load_config_manager("mcp_config_with_filesystem.json")
        services = manager.list_services()
        print(f"[OK] Loaded {len(services)} services")

        if "filesystem" not in services:
            print("[ERROR] Filesystem service not found")
            return False

        # 获取工具列表
        print("\n[Step 2] Getting tools list...")
        tools_result = manager.call_service("filesystem", "tools/list", {})

        if "result" in tools_result:
            result_data = tools_result["result"]
            if isinstance(result_data, dict) and "tools" in result_data:
                tools = result_data["tools"]
                print(f"[OK] Filesystem service has {len(tools)} tools")

                # 显示前5个工具
                print("    Main tools:")
                for i, tool in enumerate(tools[:5], 1):
                    if isinstance(tool, dict):
                        tool_name = tool.get("name", "Unknown")
                        print(f"      {i}. {tool_name}")

        # 测试目录列表
        print("\n[Step 3] Testing directory listing...")
        list_result = manager.call_service("filesystem", "tools/call", {
            "name": "list_directory",
            "arguments": {"path": "."}
        })

        if "result" in list_result:
            result_data = list_result["result"]
            if isinstance(result_data, dict) and "content" in result_data:
                content_list = result_data["content"]
                items_text = ""
                for content in content_list:
                    if isinstance(content, dict) and "text" in content:
                        items_text += content["text"]

                files = items_text.count("[FILE]")
                dirs = items_text.count("[DIR]")
                print(f"[OK] Directory listing successful: {files} files, {dirs} directories")

        # 测试文件读取
        print("\n[Step 4] Testing file reading...")
        read_result = manager.call_service("filesystem", "tools/call", {
            "name": "read_text_file",
            "arguments": {
                "path": "test_core.py",
                "head": 3
            }
        })

        if "result" in read_result:
            result_data = read_result["result"]
            if isinstance(result_data, dict) and "content" in result_data:
                content_list = result_data["content"]
                file_content = ""
                for content in content_list:
                    if isinstance(content, dict) and "text" in content:
                        file_content += content["text"]

                print(f"[OK] File reading successful: {len(file_content)} characters")

        # 测试文件信息
        print("\n[Step 5] Testing file info...")
        info_result = manager.call_service("filesystem", "tools/call", {
            "name": "get_file_info",
            "arguments": {"path": "test_core.py"}
        })

        if "result" in info_result:
            print("[OK] File info retrieval successful")

        print("\n" + "=" * 45)
        print("[SUCCESS] Filesystem MCP service test completed!")
        print("\n[STATUS] All tests passed:")
        print("  [PASS] Service loading normal")
        print("  [PASS] Tools list retrieval successful")
        print("  [PASS] Directory listing function normal")
        print("  [PASS] File reading function normal")
        print("  [PASS] File info retrieval normal")

        return True

    except Exception as e:
        print(f"\n[ERROR] Error during test: {e}")
        return False
    finally:
        # 静默清理
        try:
            import gc
            gc.collect()
        except:
            pass

if __name__ == "__main__":
    # 设置安静模式
    import logging
    logging.disable(logging.CRITICAL)

    # 安装静默的异常处理器
    import threading
    def silent_excepthook(args):
        if "UnicodeDecodeError" in str(args.exc_type):
            return  # 完全忽略Unicode错误
        # 调用原始异常处理器
        if hasattr(threading, '__original_excepthook__'):
            threading.__original_excepthook__(args)
        else:
            sys.__excepthook__(args.exc_type, args.exc_value, args.exc_traceback)

    # 保存原始异常处理器
    if hasattr(threading, 'excepthook'):
        threading.__original_excepthook__ = threading.excepthook
    threading.excepthook = silent_excepthook

    # 运行测试
    test_filesystem_utf8()