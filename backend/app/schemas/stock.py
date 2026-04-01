from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class StockMarket(str, Enum):
    """Stock market enumeration"""
    SHANGHAI = "SH"  # 上海
    SHENZHEN = "SZ"  # 深圳
    HONGKONG = "HK"  # 香港
    US = "US"  # 美国
    TAIWAN = "TW"  # 台湾
    OTHER = "OTHER"


class StockSector(str, Enum):
    """Stock sector enumeration"""
    TECHNOLOGY = "technology"
    FINANCIAL = "financial"
    HEALTHCARE = "healthcare"
    CONSUMER = "consumer"
    INDUSTRIAL = "industrial"
    ENERGY = "energy"
    MATERIALS = "materials"
    UTILITIES = "utilities"
    REAL_ESTATE = "real_estate"
    OTHER = "other"


class StockCreate(BaseModel):
    """Request for creating/updating stock information"""
    code: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=100)
    market: StockMarket
    sector: StockSector
    industry: Optional[str] = None
    description: Optional[str] = None
    meta_data: Dict[str, str] = Field(default_factory=dict)


class StockResponse(BaseModel):
    """Response for stock data"""
    id: str
    code: str
    name: str
    market: StockMarket
    sector: StockSector
    industry: Optional[str]
    description: Optional[str]
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    meta_data: Dict[str, str]
    related_entities: List[str] = Field(default_factory=list)

    class Config:
        from_attributes = True


class StockPrice(BaseModel):
    """Stock price data"""
    stock_code: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    adj_close: Optional[float] = None


class StockImpactHistory(BaseModel):
    """Historical impact data for a stock"""
    stock_code: str
    event_id: str
    event_title: str
    event_date: datetime
    impact_score: float
    confidence: float
    price_change_1d: Optional[float] = None
    price_change_5d: Optional[float] = None
    price_change_20d: Optional[float] = None
    analyzed_at: datetime


class StockStats(BaseModel):
    """Stock statistics"""
    stock_code: str
    total_events: int
    avg_impact_score: float
    max_positive_impact: float
    max_negative_impact: float
    correlation_score: Optional[float] = None
    sensitivity_score: float = Field(..., ge=0.0, le=1.0)
    last_updated: datetime


class StockScreeningRequest(BaseModel):
    """Request for stock screening"""
    min_market_cap: Optional[float] = None
    max_market_cap: Optional[float] = None
    sectors: List[StockSector] = Field(default_factory=list)
    min_sensitivity: Optional[float] = Field(None, ge=0.0, le=1.0)
    max_volatility: Optional[float] = None
    limit: int = Field(100, ge=1, le=1000)
    offset: int = Field(0, ge=0)


class StockScreeningResult(BaseModel):
    """Stock screening result"""
    stock: StockResponse
    stats: StockStats
    match_score: float = Field(..., ge=0.0, le=1.0)