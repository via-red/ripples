#!/usr/bin/env python3
"""
初始化示例数据脚本
用于在开发环境中填充示例数据
"""

import asyncio
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import AsyncSessionLocal
from app.models.stock import Stock
from app.models.event import Event
from sqlalchemy import select


async def init_sample_data():
    """初始化示例数据"""
    print("开始初始化示例数据...")

    async with AsyncSessionLocal() as session:
        try:
            # 检查是否已有数据
            result = await session.execute(select(Stock).limit(1))
            existing_stocks = result.scalars().first()

            if existing_stocks:
                print("数据库中已有数据，跳过初始化...")
                return

            print("创建示例股票数据...")
            # 示例股票数据
            sample_stocks = [
                Stock(
                    code="TSM",
                    name="台积电",
                    market="TW",
                    sector="technology",
                    industry="半导体制造",
                    description="台湾积体电路制造公司，全球最大半导体代工厂",
                    market_cap=550.0,
                    pe_ratio=18.5,
                    pb_ratio=4.2,
                    dividend_yield=1.8,
                    sensitivity_score=0.82
                ),
                Stock(
                    code="NVDA",
                    name="英伟达",
                    market="US",
                    sector="technology",
                    industry="半导体设计",
                    description="美国半导体公司，专注于GPU和AI芯片",
                    market_cap=1200.0,
                    pe_ratio=65.3,
                    pb_ratio=25.8,
                    dividend_yield=0.1,
                    sensitivity_score=0.95
                ),
                Stock(
                    code="AAPL",
                    name="苹果",
                    market="US",
                    sector="technology",
                    industry="消费电子",
                    description="美国科技公司，生产iPhone、iPad等产品",
                    market_cap=2800.0,
                    pe_ratio=28.7,
                    pb_ratio=36.5,
                    dividend_yield=0.6,
                    sensitivity_score=0.65
                ),
                Stock(
                    code="MSFT",
                    name="微软",
                    market="US",
                    sector="technology",
                    industry="软件",
                    description="美国科技公司，Windows和Office开发商",
                    market_cap=2200.0,
                    pe_ratio=32.4,
                    pb_ratio=12.8,
                    dividend_yield=0.8,
                    sensitivity_score=0.58
                ),
                Stock(
                    code="JPM",
                    name="摩根大通",
                    market="US",
                    sector="financial",
                    industry="银行",
                    description="美国跨国投资银行和金融服务公司",
                    market_cap=480.0,
                    pe_ratio=10.2,
                    pb_ratio=1.5,
                    dividend_yield=2.8,
                    sensitivity_score=0.72
                ),
                Stock(
                    code="PFE",
                    name="辉瑞",
                    market="US",
                    sector="healthcare",
                    industry="制药",
                    description="美国跨国制药和生物技术公司",
                    market_cap=210.0,
                    pe_ratio=15.8,
                    pb_ratio=2.1,
                    dividend_yield=3.2,
                    sensitivity_score=0.68
                )
            ]

            session.add_all(sample_stocks)
            await session.commit()

            print("创建示例事件数据...")
            # 示例事件数据
            sample_event = Event(
                title="特朗普宣布对芯片加征关税",
                content="美国总统特朗普在推特宣布，将对进口芯片加征25%关税，立即生效",
                event_type="policy",
                source="twitter",
                source_url="https://twitter.com/realDonaldTrump/status/1234567890",
                tags=["关税", "芯片", "半导体", "特朗普"],
                metadata={"authority_level": "high", "language": "zh"},
                analysis_status="completed",
                impact_count=28
            )

            session.add(sample_event)
            await session.commit()

            print("示例数据初始化完成！")
            print(f"已创建 {len(sample_stocks)} 支股票数据")
            print("可以使用以下命令验证数据：")
            print("  curl http://localhost:8000/api/v1/stocks")
            print("  curl http://localhost:8000/api/v1/events")

        except Exception as e:
            await session.rollback()
            print(f"初始化失败: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(init_sample_data())