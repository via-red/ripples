from fastapi import APIRouter, HTTPException
from typing import Dict, List, Any

from app.services.mcp_server import MCPServer

router = APIRouter()

@router.get("/tools")
async def list_mcp_tools():
    """
    List available MCP tools
    """
    try:
        mcp_server = MCPServer()
        tools = await mcp_server.list_tools()
        return {"tools": tools}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing MCP tools: {str(e)}"
        )

@router.post("/tools/{tool_name}/execute")
async def execute_mcp_tool(
    tool_name: str,
    arguments: Dict[str, Any]
):
    """
    Execute an MCP tool
    """
    try:
        mcp_server = MCPServer()
        result = await mcp_server.call_tool(tool_name, arguments)
        return {"result": result}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error executing tool {tool_name}: {str(e)}"
        )

@router.get("/status")
async def get_mcp_status():
    """
    Get MCP server status
    """
    return {
        "status": "running",
        "protocol_version": "2024-11-05",
        "available_tools": 3,
        "service": "ripples-mcp-server"
    }

@router.get("/config")
async def get_mcp_config():
    """
    Get MCP configuration for OpenClaw
    """
    config = {
        "mcp": {
            "servers": {
                "ripples-engine": {
                    "command": "python",
                    "args": ["-m", "app.mcp.server"],
                    "env": {
                        "NEO4J_URI": "bolt://localhost:7687",
                        "NEO4J_USER": "neo4j",
                        "NEO4J_PASSWORD": "${NEO4J_PASSWORD}",
                        "REDIS_URL": "redis://localhost:6379/0"
                    }
                }
            }
        }
    }
    return config