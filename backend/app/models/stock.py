from sqlalchemy import Column, String, Float, DateTime, JSON, Integer, DECIMAL, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Stock(Base):
    """Stock model representing a company"""
    __tablename__ = "stocks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    market = Column(String(10), nullable=False, index=True)
    sector = Column(String(50), nullable=False, index=True)
    industry = Column(String(100))
    description = Column(String)
    market_cap = Column(DECIMAL(20, 2))
    pe_ratio = Column(DECIMAL(10, 2))
    pb_ratio = Column(DECIMAL(10, 2))
    dividend_yield = Column(DECIMAL(5, 2))
    sensitivity_score = Column(DECIMAL(3, 2), default=0.5)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    meta_data = Column('metadata', JSON, default=dict)

    __table_args__ = (
        CheckConstraint('sensitivity_score >= 0.0 AND sensitivity_score <= 1.0', name='valid_sensitivity'),
    )

    def __repr__(self):
        return f"<Stock(code='{self.code}', name='{self.name}', market='{self.market}')>"


class StockPrice(Base):
    """Historical stock price data"""
    __tablename__ = "stock_prices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stock_code = Column(String(20), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False)
    open = Column(DECIMAL(12, 4))
    high = Column(DECIMAL(12, 4))
    low = Column(DECIMAL(12, 4))
    close = Column(DECIMAL(12, 4))
    volume = Column(DECIMAL(20, 2))
    adj_close = Column(DECIMAL(12, 4))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<StockPrice(stock_code='{self.stock_code}', date='{self.date}', close='{self.close}')>"


class StockImpact(Base):
    """Historical impact of events on stocks"""
    __tablename__ = "stock_impacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stock_code = Column(String(20), nullable=False, index=True)
    event_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    impact_score = Column(DECIMAL(4, 3), nullable=False)
    confidence = Column(DECIMAL(3, 2), nullable=False)
    price_change_1d = Column(DECIMAL(6, 3))
    price_change_5d = Column(DECIMAL(6, 3))
    price_change_20d = Column(DECIMAL(6, 3))
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint('impact_score >= -1.0 AND impact_score <= 1.0', name='valid_impact'),
        CheckConstraint('confidence >= 0.0 AND confidence <= 1.0', name='valid_confidence'),
    )

    def __repr__(self):
        return f"<StockImpact(stock_code='{self.stock_code}', event_id='{self.event_id}', impact_score='{self.impact_score}')>"