"""
py-mcp-call 安装脚本
"""

from setuptools import setup, find_packages
import os

# 读取 README 文件
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# 读取 requirements.txt
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="py-mcp-call",
    version="1.0.0",
    author="py-mcp-call Contributors",
    author_email="contact@example.com",
    description="Python wrapper for Model Context Protocol (MCP) services",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/py-mcp-call",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Distributed Computing",
        "Topic :: Utilities",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "cli": [
            "click>=8.0.0",
            "rich>=13.0.0",
            "colorama>=0.4.6",
        ],
        "async": [
            "aiohttp>=3.8.0",
            "httpx>=0.24.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "py-mcp-call=py_mcp_call.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "py_mcp_call": [
            "*.json",
            "*.yaml",
            "*.yml",
        ],
    },
    keywords="mcp model-context-protocol ai automation",
    project_urls={
        "Bug Reports": "https://github.com/your-username/py-mcp-call/issues",
        "Source": "https://github.com/your-username/py-mcp-call",
        "Documentation": "https://github.com/your-username/py-mcp-call/blob/main/README.md",
    },
)