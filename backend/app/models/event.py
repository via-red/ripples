from sqlalchemy import Column, String, Text, DateTime, JSON, Integer, DECIMAL, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Event(Base):
    """Event model representing news, social media posts, earnings reports, etc."""
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    event_type = Column(String(50), nullable=False, index=True)
    source = Column(String(50), nullable=False, index=True)
    source_url = Column(String(1000))
    published_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    tags = Column(JSON, default=list)
    meta_data = Column('metadata', JSON, default=dict)
    analysis_status = Column(String(20), default="pending", index=True)
    analysis_completed_at = Column(DateTime(timezone=True))
    impact_count = Column(Integer, default=0)

    def __repr__(self):
        return f"<Event(title='{self.title[:50]}...', event_type='{self.event_type}', source='{self.source}')>"


class EventImpact(Base):
    """Impact of events on entities"""
    __tablename__ = "event_impacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    target_entity = Column(String(100), nullable=False, index=True)
    target_type = Column(String(50), nullable=False)
    impact_score = Column(DECIMAL(4, 3), nullable=False)
    confidence = Column(DECIMAL(3, 2), nullable=False)
    propagation_path = Column(JSON, default=list)
    hop_count = Column(Integer, nullable=False)
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint('impact_score >= -1.0 AND impact_score <= 1.0', name='valid_impact'),
        CheckConstraint('confidence >= 0.0 AND confidence <= 1.0', name='valid_confidence'),
    )

    def __repr__(self):
        return f"<EventImpact(event_id='{self.event_id}', target_entity='{self.target_entity}', impact_score='{self.impact_score}')>"