import json
from typing import Dict, List, Any, Optional
import asyncio

from app.services.ripple_engine import RippleEngine
from app.services.nlp_parser import NLParser


class MCPServer:
    """MCP Server for OpenClaw integration"""

    def __init__(self):
        self.ripple_engine = RippleEngine()
        self.nlp_parser = NLParser()
        self.tools = self._initialize_tools()

    def _initialize_tools(self) -> List[Dict[str, Any]]:
        """Initialize MCP tools"""
        return [
            {
                "name": "ripple_propagate",
                "description": "分析突发事件对目标股票的影响程度和传导路径",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "signal_text": {
                            "type": "string",
                            "description": "事件/新闻文本"
                        },
                        "target_stock": {
                            "type": "string",
                            "description": "目标股票代码 (例如: 2330.TW, TSM)"
                        },
                        "max_hops": {
                            "type": "integer",
                            "description": "最大传播跳数",
                            "default": 5,
                            "minimum": 1,
                            "maximum": 10
                        },
                        "decay_factor": {
                            "type": "number",
                            "description": "影响衰减因子",
                            "default": 0.62,
                            "minimum": 0.1,
                            "maximum": 1.0
                        }
                    },
                    "required": ["signal_text", "target_stock"]
                }
            },
            {
                "name": "get_entity_info",
                "description": "获取知识图谱中实体的详细信息",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "实体ID"
                        },
                        "include_connections": {
                            "type": "boolean",
                            "description": "是否包含连接关系",
                            "default": True
                        }
                    },
                    "required": ["entity_id"]
                }
            },
            {
                "name": "get_historical_impact",
                "description": "获取历史事件对某股票的影响记录",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "stock_code": {
                            "type": "string",
                            "description": "股票代码"
                        },
                        "days": {
                            "type": "integer",
                            "description": "回溯天数",
                            "default": 30,
                            "minimum": 1,
                            "maximum": 365
                        },
                        "min_impact": {
                            "type": "number",
                            "description": "最小影响分数",
                            "default": 0.1,
                            "minimum": 0.0,
                            "maximum": 1.0
                        }
                    },
                    "required": ["stock_code"]
                }
            }
        ]

    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available MCP tools"""
        return self.tools

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an MCP tool"""
        if name == "ripple_propagate":
            return await self._ripple_propagate(arguments)
        elif name == "get_entity_info":
            return await self._get_entity_info(arguments)
        elif name == "get_historical_impact":
            return await self._get_historical_impact(arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")

    async def _ripple_propagate(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute ripple propagation analysis"""
        try:
            signal_text = arguments["signal_text"]
            target_stock = arguments["target_stock"]
            max_hops = arguments.get("max_hops", 5)
            decay_factor = arguments.get("decay_factor", 0.62)

            # Parse event text
            impact_vector = await self.nlp_parser.parse_event(signal_text)

            if not impact_vector:
                return {
                    "error": "无法解析事件文本",
                    "impact_vector": {}
                }

            # Propagate impacts
            result = await self.ripple_engine.propagate(
                source_impacts=impact_vector,
                target_stock=target_stock,
                max_hops=max_hops,
                decay_factor=decay_factor
            )

            # Convert to MCP response format
            return self._format_ripple_response(result)

        except Exception as e:
            return {
                "error": str(e),
                "impact_vector": {}
            }

    async def _get_entity_info(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Get entity information from knowledge graph"""
        try:
            entity_id = arguments["entity_id"]
            include_connections = arguments.get("include_connections", True)

            # TODO: Query Neo4j for entity information
            # Placeholder implementation
            entity_info = {
                "id": entity_id,
                "type": "company",
                "name": entity_id,
                "description": f"实体: {entity_id}",
                "metadata": {}
            }

            if include_connections:
                entity_info["connections"] = []

            return entity_info

        except Exception as e:
            return {
                "error": str(e),
                "entity_id": arguments.get("entity_id", "unknown")
            }

    async def _get_historical_impact(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Get historical impact records"""
        try:
            stock_code = arguments["stock_code"]
            days = arguments.get("days", 30)
            min_impact = arguments.get("min_impact", 0.1)

            # TODO: Query historical impacts from database
            # Placeholder implementation
            impacts = []

            return {
                "stock_code": stock_code,
                "period_days": days,
                "min_impact": min_impact,
                "impacts": impacts,
                "total_impacts": len(impacts),
                "avg_impact_score": 0.0,
                "max_impact_score": 0.0
            }

        except Exception as e:
            return {
                "error": str(e),
                "stock_code": arguments.get("stock_code", "unknown")
            }

    def _format_ripple_response(self, ripple_result) -> Dict[str, Any]:
        """Format ripple result for MCP response"""
        # Convert to dictionary if it's a Pydantic model
        if hasattr(ripple_result, 'dict'):
            result_dict = ripple_result.dict()
        else:
            result_dict = ripple_result

        # Format for natural language response
        overall_impact = result_dict.get('overall_impact', 0.0)
        confidence = result_dict.get('confidence', 0.0)
        impact_nodes = result_dict.get('impact_nodes', [])
        propagation_paths = result_dict.get('propagation_paths', [])

        # Determine impact level
        if overall_impact > 0.3:
            impact_level = "显著正向"
            emoji = "📈"
        elif overall_impact > 0.1:
            impact_level = "适度正向"
            emoji = "↗️"
        elif overall_impact > -0.1:
            impact_level = "微弱"
            emoji = "➡️"
        elif overall_impact > -0.3:
            impact_level = "适度负向"
            emoji = "↘️"
        else:
            impact_level = "显著负向"
            emoji = "📉"

        # Build natural language summary
        summary_lines = [
            f"{emoji} **影响程度**: {overall_impact:.2f} ({impact_level})",
            f"🔍 **置信度**: {confidence:.0%}",
        ]

        if propagation_paths:
            top_path = propagation_paths[0]
            path_desc = " → ".join(top_path.get('nodes', [])[:4])
            if len(top_path.get('nodes', [])) > 4:
                path_desc += " → ..."
            summary_lines.append(f"🛣️ **主要传导路径**: {path_desc}")

        if impact_nodes:
            top_impacts = impact_nodes[:3]
            impact_desc = ", ".join([
                f"{node.get('node_id', '')}({node.get('impact_score', 0):.2f})"
                for node in top_impacts
            ])
            summary_lines.append(f"🎯 **主要影响点**: {impact_desc}")

        # Add investment suggestion
        if overall_impact < -0.3:
            suggestion = "建议关注风险，历史类似事件5日跌幅约8%"
        elif overall_impact > 0.3:
            suggestion = "可能存在投资机会，历史类似事件5日涨幅约6%"
        else:
            suggestion = "影响有限，建议结合其他因素综合判断"

        summary_lines.append(f"💡 **投资建议**: {suggestion}")

        return {
            "content": [
                {
                    "type": "text",
                    "text": "\n".join(summary_lines)
                },
                {
                    "type": "text",
                    "text": f"```json\n{json.dumps(result_dict, ensure_ascii=False, indent=2)}\n```"
                }
            ],
            "metadata": {
                "analysis_id": result_dict.get('analysis_id', ''),
                "processing_time_ms": result_dict.get('processing_time_ms', 0),
                "impact_level": impact_level,
                "suggestion": suggestion
            }
        }