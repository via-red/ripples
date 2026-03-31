-- Ripples Database Initialization Script
-- Creates basic tables if they don't exist (SQLAlchemy will handle actual schema)

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create events table (basic structure, SQLAlchemy will create detailed schema)
CREATE TABLE IF NOT EXISTS events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    source VARCHAR(50) NOT NULL,
    source_url TEXT,
    published_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    tags JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    analysis_status VARCHAR(20) DEFAULT 'pending',
    analysis_completed_at TIMESTAMP WITH TIME ZONE,
    impact_count INTEGER DEFAULT 0
);

-- Create stocks table
CREATE TABLE IF NOT EXISTS stocks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    market VARCHAR(10) NOT NULL,
    sector VARCHAR(50) NOT NULL,
    industry VARCHAR(100),
    description TEXT,
    market_cap DECIMAL(20,2),
    pe_ratio DECIMAL(10,2),
    pb_ratio DECIMAL(10,2),
    dividend_yield DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}',
    sensitivity_score DECIMAL(3,2) DEFAULT 0.5,
    CONSTRAINT valid_sensitivity CHECK (sensitivity_score >= 0.0 AND sensitivity_score <= 1.0)
);

-- Create stock_prices table for historical price data
CREATE TABLE IF NOT EXISTS stock_prices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    stock_code VARCHAR(20) NOT NULL REFERENCES stocks(code) ON DELETE CASCADE,
    date DATE NOT NULL,
    open DECIMAL(12,4),
    high DECIMAL(12,4),
    low DECIMAL(12,4),
    close DECIMAL(12,4),
    volume BIGINT,
    adj_close DECIMAL(12,4),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_code, date)
);

-- Create event_impacts table
CREATE TABLE IF NOT EXISTS event_impacts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    target_entity VARCHAR(100) NOT NULL,
    target_type VARCHAR(50) NOT NULL,
    impact_score DECIMAL(4,3) NOT NULL,
    confidence DECIMAL(3,2) NOT NULL,
    propagation_path JSONB DEFAULT '[]',
    hop_count INTEGER NOT NULL,
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_impact CHECK (impact_score >= -1.0 AND impact_score <= 1.0),
    CONSTRAINT valid_confidence CHECK (confidence >= 0.0 AND confidence <= 1.0)
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_events_event_type ON events(event_type);
CREATE INDEX IF NOT EXISTS idx_events_source ON events(source);
CREATE INDEX IF NOT EXISTS idx_events_published_at ON events(published_at);
CREATE INDEX IF NOT EXISTS idx_events_analysis_status ON events(analysis_status);
CREATE INDEX IF NOT EXISTS idx_stocks_code ON stocks(code);
CREATE INDEX IF NOT EXISTS idx_stocks_market ON stocks(market);
CREATE INDEX IF NOT EXISTS idx_stocks_sector ON stocks(sector);
CREATE INDEX IF NOT EXISTS idx_stock_prices_stock_code_date ON stock_prices(stock_code, date);
CREATE INDEX IF NOT EXISTS idx_event_impacts_event_id ON event_impacts(event_id);
CREATE INDEX IF NOT EXISTS idx_event_impacts_target_entity ON event_impacts(target_entity);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
DROP TRIGGER IF EXISTS update_events_updated_at ON events;
CREATE TRIGGER update_events_updated_at
    BEFORE UPDATE ON events
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_stocks_updated_at ON stocks;
CREATE TRIGGER update_stocks_updated_at
    BEFORE UPDATE ON stocks
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Insert some sample data for development
INSERT INTO stocks (code, name, market, sector, industry, description, market_cap, pe_ratio, pb_ratio, dividend_yield, sensitivity_score)
VALUES
    ('TSM', '台积电', 'TW', 'technology', '半导体制造', '台湾积体电路制造公司，全球最大半导体代工厂', 550.0, 18.5, 4.2, 1.8, 0.82),
    ('NVDA', '英伟达', 'US', 'technology', '半导体设计', '美国半导体公司，专注于GPU和AI芯片', 1200.0, 65.3, 25.8, 0.1, 0.95),
    ('AAPL', '苹果', 'US', 'technology', '消费电子', '美国科技公司，生产iPhone、iPad等产品', 2800.0, 28.7, 36.5, 0.6, 0.65),
    ('MSFT', '微软', 'US', 'technology', '软件', '美国科技公司，Windows和Office开发商', 2200.0, 32.4, 12.8, 0.8, 0.58),
    ('JPM', '摩根大通', 'US', 'financial', '银行', '美国跨国投资银行和金融服务公司', 480.0, 10.2, 1.5, 2.8, 0.72),
    ('PFE', '辉瑞', 'US', 'healthcare', '制药', '美国跨国制药和生物技术公司', 210.0, 15.8, 2.1, 3.2, 0.68)
ON CONFLICT (code) DO NOTHING;

-- Sample event
INSERT INTO events (title, content, event_type, source, source_url, published_at, tags, analysis_status, analysis_completed_at, impact_count)
VALUES (
    '特朗普宣布对芯片加征关税',
    '美国总统特朗普在推特宣布，将对进口芯片加征25%关税，立即生效',
    'policy',
    'twitter',
    'https://twitter.com/realDonaldTrump/status/1234567890',
    '2024-01-01T12:00:00Z',
    '["关税", "芯片", "半导体", "特朗普"]',
    'completed',
    '2024-01-01T12:07:30Z',
    28
) ON CONFLICT DO NOTHING;