from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class EventType(str, Enum):
    """Event type enumeration"""
    NEWS = "news"
    SOCIAL_MEDIA = "social_media"
    EARNINGS = "earnings"
    POLICY = "policy"
    MACRO = "macro"
    INDUSTRY = "industry"
    COMPANY = "company"
    OTHER = "other"


class EventSource(str, Enum):
    """Event source enumeration"""
    TWITTER = "twitter"
    WEIBO = "weibo"
    NEWS_SITE = "news_site"
    OFFICIAL = "official"
    FINANCIAL_REPORT = "financial_report"
    REGULATORY = "regulatory"
    OTHER = "other"


class EventCreate(BaseModel):
    """Request for creating an event"""
    title: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    event_type: EventType = Field(EventType.NEWS)
    source: EventSource = Field(EventSource.NEWS_SITE)
    source_url: Optional[str] = None
    published_at: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)
    meta_data: Dict[str, str] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "特朗普宣布对芯片加征关税",
                "content": "美国总统特朗普在推特宣布，将对进口芯片加征25%关税...",
                "event_type": "policy",
                "source": "twitter",
                "source_url": "https://twitter.com/realDonaldTrump/status/1234567890",
                "published_at": "2024-01-01T12:00:00Z",
                "tags": ["关税", "芯片", "半导体", "特朗普"],
                "meta_data": {
                    "authority_level": "high",
                    "language": "zh"
                }
            }
        }


class EventResponse(BaseModel):
    """Response for event data"""
    id: str
    title: str
    content: str
    event_type: EventType
    source: EventSource
    source_url: Optional[str]
    published_at: datetime
    created_at: datetime
    updated_at: datetime
    tags: List[str]
    meta_data: Dict[str, str]
    analysis_status: str  # pending, processing, completed, failed
    analysis_completed_at: Optional[datetime]
    impact_count: int = 0

    class Config:
        from_attributes = True


class EventImpact(BaseModel):
    """Impact result for an event"""
    event_id: str
    target_entity: str
    target_type: str
    impact_score: float = Field(..., ge=-1.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    propagation_path: List[str]
    hop_count: int
    calculated_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "event_123",
                "target_entity": "TSM",
                "target_type": "company",
                "impact_score": -0.73,
                "confidence": 0.85,
                "propagation_path": ["trump_tweet", "chip_tariff", "semiconductor_industry", "TSMC"],
                "hop_count": 3,
                "calculated_at": "2024-01-01T12:05:00Z"
            }
        }


class EventStats(BaseModel):
    """Event statistics"""
    total_events: int
    events_by_type: Dict[str, int]
    events_by_source: Dict[str, int]
    events_by_day: Dict[str, int]
    avg_impact_score: float
    most_impactful_event: Optional[Dict[str, str]]


class TrendingEvent(BaseModel):
    """Trending event data"""
    event_id: str
    title: str
    event_type: str
    source: str
    mention_count: int
    avg_impact_score: float
    trending_score: float