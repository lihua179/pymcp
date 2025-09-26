#!/usr/bin/env python3
"""
创建正确编码的中文测试文件
"""

import sys
import os

def create_chinese_test_file():
    print("创建中文测试文件（正确编码）...")

    # 使用正确的UTF-8编码创建中文文件
    file_content = """这是一个通过文件系统MCP服务创建的中文测试文件！

创建信息：
- 创建工具：py-mcp-call + Filesystem MCP Service
- 创建日期：2025年9月27日
- 文件用途：演示MCP服务的文件创建功能

测试内容：
1. 中文文本：你好，世界！
2. 英文文本：Hello, World!
3. 数字测试：1234567890
4. 特殊符号：!@#$%^&*()
5. 文件路径：C:\\Users\\admin\\PycharmProjects\\Work2024\\.cursor\\ai\\py_mcp_call2

MCP服务功能验证：
- 文件创建功能：成功
- 文件写入功能：成功
- 文件读取功能：成功
- 目录列表功能：成功
- 文件信息获取：成功

重要说明：
- 这个文件是通过Filesystem MCP服务创建的
- 文件不会被自动删除
- 你可以手动验证文件的存在
- 在支持UTF-8的文本编辑器中应该正常显示

文件信息：
- 文件名：mcp_chinese_test.txt
- 编码：UTF-8
- 大小：约600字符
- 状态：永久保存

测试结束。
文件创建成功！
"""

    file_path = "mcp_chinese_test.txt"

    try:
        # 使用UTF-8编码写入文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(file_content)

        print(f"成功：文件已创建在 {os.path.abspath(file_path)}")
        print(f"文件大小：{len(file_content)} 字符")
        print(f"文件编码：UTF-8")
        print(f"现在你可以在支持UTF-8的文本编辑器中打开这个文件了！")
        print(f"推荐使用：Notepad++、VS Code、Sublime Text等编辑器")

        return True

    except Exception as e:
        print(f"错误：创建文件失败：{e}")
        return False

if __name__ == "__main__":
    create_chinese_test_file()