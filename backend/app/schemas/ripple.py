from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


class ImpactNode(BaseModel):
    """Impact on a single node"""
    node_id: str
    node_type: str  # company, industry, product, etc.
    impact_score: float = Field(..., ge=-1.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    description: Optional[str] = None


class PropagationPath(BaseModel):
    """A single propagation path"""
    nodes: List[str]
    weights: List[float]
    total_impact: float
    hop_count: int


class RippleRequest(BaseModel):
    """Request for ripple propagation analysis"""
    signal_text: str = Field(..., min_length=1, description="Event/news text to analyze")
    target_stock: str = Field(..., min_length=1, description="Target stock code (e.g., 2330.TW, TSM)")
    max_hops: Optional[int] = Field(5, ge=1, le=10, description="Maximum propagation hops")
    decay_factor: Optional[float] = Field(0.62, ge=0.1, le=1.0, description="Impact decay factor per hop")


class RippleResponse(BaseModel):
    """Response from ripple propagation analysis"""
    analysis_id: str
    signal_text: str
    target_stock: str
    overall_impact: float = Field(..., ge=-1.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    impact_nodes: List[ImpactNode]
    propagation_paths: List[PropagationPath]
    top_impact_sources: List[Dict[str, float]]
    created_at: datetime
    processing_time_ms: float

    class Config:
        json_schema_extra = {
            "example": {
                "analysis_id": "ripple_12345",
                "signal_text": "特朗普宣布对芯片加征关税",
                "target_stock": "2330.TW",
                "overall_impact": -0.73,
                "confidence": 0.85,
                "impact_nodes": [
                    {
                        "node_id": "semiconductor_industry",
                        "node_type": "industry",
                        "impact_score": -0.65,
                        "confidence": 0.8,
                        "description": "半导体行业受到关税冲击"
                    }
                ],
                "propagation_paths": [
                    {
                        "nodes": ["trump_tweet", "chip_tariff", "semiconductor_industry", "TSMC"],
                        "weights": [0.9, 0.8, 0.7],
                        "total_impact": -0.73,
                        "hop_count": 3
                    }
                ],
                "top_impact_sources": [
                    {"chip_tariff": -0.82},
                    {"semiconductor_industry": -0.65}
                ],
                "created_at": "2024-01-01T12:00:00Z",
                "processing_time_ms": 2450.5
            }
        }