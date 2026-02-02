"""
MCP 适配器 - 将 MCP 接口转换为 LLM 标准格式
"""

from typing import Dict, Any, List, Optional

class LLMAdapter:
    """将 MCP 工具转换为各种 LLM 的函数调用格式"""

    @staticmethod
    def to_openai_tool(mcp_tool: Dict[str, Any]) -> Dict[str, Any]:
        """
        将 MCP 工具格式转换为 OpenAI 工具格式
        
        Args:
            mcp_tool: MCP tools/list 返回的单个工具对象
            
        Returns:
            OpenAI 兼容的 tool 字典
        """
        name = mcp_tool.get("name", "unnamed_tool")
        description = mcp_tool.get("description", "")
        input_schema = mcp_tool.get("inputSchema", {})
        
        return {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": input_schema
            }
        }

    @staticmethod
    def to_openai_tools(mcp_tools_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量转换多个工具"""
        return [LLMAdapter.to_openai_tool(tool) for tool in mcp_tools_list]

    @staticmethod
    def to_anthropic_tool(mcp_tool: Dict[str, Any]) -> Dict[str, Any]:
        """
        将 MCP 工具格式转换为 Anthropic 工具格式
        """
        return {
            "name": mcp_tool.get("name"),
            "description": mcp_tool.get("description"),
            "input_schema": mcp_tool.get("inputSchema")
        }

    @staticmethod
    def to_anthropic_tools(mcp_tools_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [LLMAdapter.to_anthropic_tool(tool) for tool in mcp_tools_list]
