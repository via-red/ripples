#!/usr/bin/env python3
"""
MCP Server for Ripples Engine
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio

from app.services.mcp_server import MCPServer


async def main():
    """Main MCP server entry point"""
    # Create MCP server instance
    server = Server("ripples-engine")

    # Create our tool server
    tool_server = MCPServer()

    @server.list_tools()
    async def handle_list_tools():
        """Handle list_tools request"""
        tools = await tool_server.list_tools()
        return tools

    @server.call_tool()
    async def handle_call_tool(name: str, arguments: dict):
        """Handle call_tool request"""
        result = await tool_server.call_tool(name, arguments)
        return result

    # Initialize with stdio transport
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="ripples-engine",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())