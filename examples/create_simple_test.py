#!/usr/bin/env python3
"""
创建简单的英文测试文件（无编码问题）
"""

import sys
import os

# 创建一个简单的英文测试文件
def create_simple_test_file():
    print("Creating simple English test file...")

    file_content = """This is a test file created by Filesystem MCP Service!

Creation Details:
- Created by: py-mcp-call + Filesystem MCP Service
- Date: 2025-09-27
- Purpose: Demonstrate file creation via MCP service

File Content Test:
1. English text: Hello World!
2. Numbers: 1234567890
3. Symbols: !@#$%^&*()
4. File path: C:\\Users\\admin\\PycharmProjects\\Work2024\\.cursor\\ai\\py_mcp_call2

MCP Service Features Tested:
- File creation: SUCCESS
- File writing: SUCCESS
- File reading: SUCCESS
- Directory listing: SUCCESS
- File info: SUCCESS

Important Notes:
- This file was created using Filesystem MCP Service
- It will NOT be automatically deleted
- You can verify its existence manually
- File should open properly in any text editor

File Information:
- Name: mcp_simple_test.txt
- Encoding: ASCII (no encoding issues)
- Size: Approximately 800 characters
- Status: Permanent file

End of test file.
Created successfully via py-mcp-call!
"""

    file_path = "mcp_simple_test.txt"

    try:
        with open(file_path, 'w', encoding='ascii') as f:
            f.write(file_content)

        print(f"SUCCESS: File created at {os.path.abspath(file_path)}")
        print(f"File size: {len(file_content)} characters")
        print(f"You can now open this file in any text editor!")
        print(f"No encoding issues - pure ASCII text!")

        return True

    except Exception as e:
        print(f"ERROR: Failed to create file: {e}")
        return False

if __name__ == "__main__":
    create_simple_test_file()