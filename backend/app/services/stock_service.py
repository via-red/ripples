from typing import List, Optional, Dict
from datetime import datetime, timedelta

from app.schemas.stock import (
    StockResponse, StockImpactHistory, StockStats,
    StockScreeningRequest, StockScreeningResult
)
from app.core.neo4j import Neo4jConnection


class StockService:
    """Service for stock-related operations"""

    async def get_stocks(
        self,
        market: Optional[str] = None,
        sector: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[StockResponse]:
        """
        Get stocks with filters
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import Stock
        from sqlalchemy import select, and_
        from app.schemas.stock import StockResponse

        async with AsyncSessionLocal() as session:
            query = select(Stock)

            filters = []
            if market:
                filters.append(Stock.market == market)
            if sector:
                filters.append(Stock.sector == sector)

            if filters:
                query = query.where(and_(*filters))

            query = query.order_by(Stock.code).offset(offset).limit(limit)
            result = await session.execute(query)
            stocks = result.scalars().all()

            # Convert to response schemas
            stock_responses = []
            for stock in stocks:
                # Get related entities from Neo4j
                related_entities = await self._get_related_entities(stock.code)
                stock_dict = StockResponse.from_orm(stock).dict()
                stock_dict['related_entities'] = related_entities
                stock_responses.append(StockResponse(**stock_dict))

            return stock_responses

    async def get_stock(self, stock_code: str) -> Optional[StockResponse]:
        """
        Get stock by code
        """
        from app.schemas.stock import StockResponse

        stock = await self._get_stock_from_db(stock_code)
        if not stock:
            return None

        # Get related entities from Neo4j
        related_entities = await self._get_related_entities(stock_code)

        # Convert to response
        stock_dict = StockResponse.from_orm(stock).dict()
        stock_dict['related_entities'] = related_entities
        return StockResponse(**stock_dict)

    async def get_stock_impacts(
        self,
        stock_code: str,
        days: int = 30
    ) -> List[StockImpactHistory]:
        """
        Get impact history for a stock
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import StockImpact
        from app.models.event import Event
        from sqlalchemy import select, and_, desc
        from datetime import datetime, timedelta
        from app.schemas.stock import StockImpactHistory

        async with AsyncSessionLocal() as session:
            # Calculate date cutoff
            cutoff_date = datetime.utcnow() - timedelta(days=days)

            query = (
                select(StockImpact, Event)
                .join(Event, StockImpact.event_id == Event.id)
                .where(
                    and_(
                        StockImpact.stock_code == stock_code,
                        StockImpact.created_at >= cutoff_date
                    )
                )
                .order_by(desc(StockImpact.analyzed_at))
                .limit(100)
            )

            result = await session.execute(query)
            rows = result.all()

            impacts = []
            for stock_impact, event in rows:
                impacts.append(
                    StockImpactHistory(
                        stock_code=stock_code,
                        event_id=str(stock_impact.event_id),
                        event_title=event.title,
                        event_date=event.created_at,
                        impact_score=float(stock_impact.impact_score),
                        confidence=float(stock_impact.confidence),
                        price_change_1d=float(stock_impact.price_change_1d) if stock_impact.price_change_1d else None,
                        price_change_5d=float(stock_impact.price_change_5d) if stock_impact.price_change_5d else None,
                        price_change_20d=float(stock_impact.price_change_20d) if stock_impact.price_change_20d else None,
                        analyzed_at=stock_impact.analyzed_at
                    )
                )

            return impacts

    async def get_stock_stats(self, stock_code: str) -> Optional[StockStats]:
        """
        Get statistics for a stock
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import Stock, StockImpact
        from sqlalchemy import select, func, and_
        from datetime import datetime, timedelta
        from app.schemas.stock import StockStats

        async with AsyncSessionLocal() as session:
            # Get stock
            stock_query = select(Stock).where(Stock.code == stock_code)
            stock_result = await session.execute(stock_query)
            stock = stock_result.scalar_one_or_none()
            if not stock:
                return None

            # Calculate impact statistics
            stats_query = select(
                func.count(StockImpact.id).label('total_events'),
                func.avg(StockImpact.impact_score).label('avg_impact'),
                func.max(StockImpact.impact_score).label('max_positive'),
                func.min(StockImpact.impact_score).label('max_negative'),
                func.avg(StockImpact.confidence).label('avg_confidence')
            ).where(StockImpact.stock_code == stock_code)

            stats_result = await session.execute(stats_query)
            stats = stats_result.first()

            total_events = stats.total_events or 0
            avg_impact = float(stats.avg_impact or 0.0)
            max_positive = float(stats.max_positive or 0.0)
            max_negative = float(stats.max_negative or 0.0)

            # Calculate correlation score (placeholder - would require price data)
            correlation_score = None
            if total_events > 5:
                # Simple mock correlation based on impact magnitude and sign consistency
                correlation_score = min(abs(avg_impact) * 0.8 + 0.1, 0.95)

            return StockStats(
                stock_code=stock_code,
                total_events=total_events,
                avg_impact_score=avg_impact,
                max_positive_impact=max_positive,
                max_negative_impact=max_negative,
                correlation_score=correlation_score,
                sensitivity_score=float(stock.sensitivity_score) if stock.sensitivity_score else 0.5,
                last_updated=datetime.utcnow()
            )

    async def get_related_stocks(
        self,
        stock_code: str,
        max_distance: int = 2
    ) -> List[Dict]:
        """
        Get stocks related through knowledge graph
        """
        try:
            query = """
            MATCH (s {id: $stock_code})-[:BELONGS_TO|:COMPETES_WITH|:SUPPLIES*1..$max_distance]-(related)
            WHERE related.type = 'company'
               AND related.id <> $stock_code
            RETURN DISTINCT related.id as code,
                   related.name as name,
                   related.market as market,
                   min(length(path)) as distance
            ORDER BY distance, code
            LIMIT 50
            """
            params = {"stock_code": stock_code, "max_distance": max_distance}

            results = await Neo4jConnection.execute_query(query, params)

            return [
                {
                    "code": r["code"],
                    "name": r.get("name"),
                    "market": r.get("market"),
                    "distance": r["distance"]
                }
                for r in results
            ]

        except Exception as e:
            print(f"Error getting related stocks: {e}")
            return []

    async def screen_stocks(
        self,
        request: StockScreeningRequest
    ) -> List[StockScreeningResult]:
        """
        Screen stocks based on criteria
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import Stock
        from sqlalchemy import select, and_, or_
        from app.schemas.stock import StockScreeningResult, StockStats, StockResponse
        from datetime import datetime

        async with AsyncSessionLocal() as session:
            query = select(Stock)

            filters = []
            if request.min_market_cap is not None:
                filters.append(Stock.market_cap >= request.min_market_cap)
            if request.max_market_cap is not None:
                filters.append(Stock.market_cap <= request.max_market_cap)
            if request.sectors:
                filters.append(Stock.sector.in_(request.sectors))
            if request.min_sensitivity is not None:
                filters.append(Stock.sensitivity_score >= request.min_sensitivity)

            if filters:
                query = query.where(and_(*filters))

            query = query.order_by(Stock.market_cap.desc()).limit(request.limit).offset(request.offset)
            result = await session.execute(query)
            stocks = result.scalars().all()

            results = []
            for stock in stocks:
                # Get stock stats
                stats = await self.get_stock_stats(stock.code)
                if not stats:
                    continue

                # Calculate match score based on criteria
                match_score = 0.5  # base score
                if request.min_sensitivity is not None and stock.sensitivity_score:
                    # Higher sensitivity is better for screening
                    sensitivity_norm = float(stock.sensitivity_score)
                    match_score += sensitivity_norm * 0.3

                if request.min_market_cap is not None and stock.market_cap:
                    # Larger market cap is better
                    cap_norm = min(float(stock.market_cap) / (request.min_market_cap * 10), 1.0)
                    match_score += cap_norm * 0.2

                # Cap score
                match_score = min(max(match_score, 0.0), 1.0)

                # Get related entities
                related_entities = await self._get_related_entities(stock.code)
                stock_dict = StockResponse.from_orm(stock).dict()
                stock_dict['related_entities'] = related_entities
                stock_response = StockResponse(**stock_dict)

                results.append(
                    StockScreeningResult(
                        stock=stock_response,
                        stats=stats,
                        match_score=match_score
                    )
                )

            # Sort by match score
            results.sort(key=lambda x: x.match_score, reverse=True)
            return results

    async def get_sector_performance(self, sector: str) -> Dict:
        """
        Get performance metrics for a sector
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import Stock, StockImpact
        from sqlalchemy import select, func, and_
        from datetime import datetime, timedelta

        async with AsyncSessionLocal() as session:
            # Get stocks in this sector
            stocks_query = select(Stock).where(Stock.sector == sector)
            stocks_result = await session.execute(stocks_query)
            stocks = stocks_result.scalars().all()

            if not stocks:
                return {
                    "sector": sector,
                    "avg_impact_score": 0.0,
                    "volatility": 0.0,
                    "top_stocks": [],
                    "performance_trend": []
                }

            stock_codes = [stock.code for stock in stocks]

            # Calculate recent impact statistics for these stocks
            cutoff_date = datetime.utcnow() - timedelta(days=30)
            stats_query = select(
                func.avg(StockImpact.impact_score).label('avg_impact'),
                func.stddev(StockImpact.impact_score).label('std_impact'),
                func.count(StockImpact.id).label('impact_count')
            ).where(
                and_(
                    StockImpact.stock_code.in_(stock_codes),
                    StockImpact.analyzed_at >= cutoff_date
                )
            )

            stats_result = await session.execute(stats_query)
            stats = stats_result.first()

            avg_impact = float(stats.avg_impact or 0.0)
            volatility = float(stats.std_impact or 0.0)
            impact_count = stats.impact_count or 0

            # Get top 5 stocks by recent impact magnitude
            top_stocks_query = select(
                StockImpact.stock_code,
                func.avg(func.abs(StockImpact.impact_score)).label('avg_abs_impact')
            ).where(
                and_(
                    StockImpact.stock_code.in_(stock_codes),
                    StockImpact.analyzed_at >= cutoff_date
                )
            ).group_by(StockImpact.stock_code).order_by(func.avg(func.abs(StockImpact.impact_score)).desc()).limit(5)

            top_stocks_result = await session.execute(top_stocks_query)
            top_stocks = [
                {"code": row.stock_code, "avg_impact": float(row.avg_abs_impact)}
                for row in top_stocks_result
            ]

            # Generate simple performance trend (last 7 days placeholder)
            performance_trend = []
            for i in range(7, 0, -1):
                date = datetime.utcnow() - timedelta(days=i)
                # Mock daily performance based on sector
                performance_trend.append({
                    "date": date.date().isoformat(),
                    "performance": avg_impact * (0.8 + 0.4 * (i % 3) / 3)  # Some variation
                })

            return {
                "sector": sector,
                "avg_impact_score": avg_impact,
                "volatility": volatility,
                "top_stocks": top_stocks,
                "performance_trend": performance_trend
            }

    async def get_market_heatmap(self, market: str) -> Dict:
        """
        Get market heatmap data
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import Stock, StockImpact
        from sqlalchemy import select, func, and_
        from datetime import datetime, timedelta
        from collections import defaultdict

        async with AsyncSessionLocal() as session:
            # Get stocks in this market
            stocks_query = select(Stock).where(Stock.market == market)
            stocks_result = await session.execute(stocks_query)
            stocks = stocks_result.scalars().all()

            if not stocks:
                return {
                    "market": market,
                    "sectors": [],
                    "heatmap_data": []
                }

            # Group by sector
            sector_data = defaultdict(list)
            for stock in stocks:
                sector_data[stock.sector].append(stock.code)

            # Calculate sector performance
            cutoff_date = datetime.utcnow() - timedelta(days=7)
            heatmap_data = []

            for sector, stock_codes in sector_data.items():
                if not stock_codes:
                    continue

                # Get recent impacts for these stocks
                impact_query = select(
                    func.avg(StockImpact.impact_score).label('avg_impact'),
                    func.count(StockImpact.id).label('impact_count')
                ).where(
                    and_(
                        StockImpact.stock_code.in_(stock_codes),
                        StockImpact.analyzed_at >= cutoff_date
                    )
                )

                impact_result = await session.execute(impact_query)
                impact_row = impact_result.first()

                avg_impact = float(impact_row.avg_impact or 0.0)
                impact_count = impact_row.impact_count or 0

                # Calculate sector score (weighted by impact count)
                sector_score = avg_impact * min(impact_count / 10, 1.0)

                heatmap_data.append({
                    "sector": sector,
                    "score": sector_score,
                    "avg_impact": avg_impact,
                    "impact_count": impact_count,
                    "stock_count": len(stock_codes)
                })

            # Sort by score (highest absolute impact)
            heatmap_data.sort(key=lambda x: abs(x["score"]), reverse=True)

            # Get unique sectors
            sectors = list(set([stock.sector for stock in stocks]))

            return {
                "market": market,
                "sectors": sectors,
                "heatmap_data": heatmap_data
            }

    async def get_top_movers(
        self,
        period: str = "1d",
        limit: int = 20
    ) -> List[Dict]:
        """
        Get top moving stocks by impact
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import StockImpact, Stock
        from sqlalchemy import select, func, and_, desc
        from datetime import datetime, timedelta

        # Map period to days
        period_days = {
            "1d": 1,
            "5d": 5,
            "20d": 20,
            "60d": 60
        }.get(period, 1)

        cutoff_date = datetime.utcnow() - timedelta(days=period_days)

        async with AsyncSessionLocal() as session:
            # Get top movers by average impact magnitude
            movers_query = select(
                StockImpact.stock_code,
                func.avg(StockImpact.impact_score).label('avg_impact'),
                func.count(StockImpact.id).label('impact_count'),
                func.max(func.abs(StockImpact.impact_score)).label('max_abs_impact'),
                Stock.name
            ).join(Stock, StockImpact.stock_code == Stock.code).where(
                StockImpact.analyzed_at >= cutoff_date
            ).group_by(
                StockImpact.stock_code, Stock.name
            ).order_by(
                desc(func.max(func.abs(StockImpact.impact_score)))
            ).limit(limit)

            movers_result = await session.execute(movers_query)
            movers = []

            for row in movers_result:
                movers.append({
                    "code": row.stock_code,
                    "name": row.name,
                    "avg_impact": float(row.avg_impact or 0.0),
                    "impact_count": row.impact_count,
                    "max_abs_impact": float(row.max_abs_impact or 0.0),
                    "period": period
                })

            return movers

    async def _get_related_entities(self, stock_code: str) -> List[str]:
        """
        Get related entity IDs from Neo4j knowledge graph for a stock
        """
        try:
            from app.core.neo4j import Neo4jConnection
            query = """
            MATCH (s {id: $stock_code})-[*1..2]-(related)
            WHERE related.type IN ['company', 'industry', 'product', 'policy']
            RETURN DISTINCT related.id as entity_id
            LIMIT 20
            """
            results = await Neo4jConnection.execute_query(query, {"stock_code": stock_code})
            return [r["entity_id"] for r in results if r.get("entity_id")]
        except Exception as e:
            print(f"Error getting related entities for {stock_code}: {e}")
            return []

    async def _get_stock_from_db(self, stock_code: str):
        """
        Get stock from database by code
        """
        from app.core.database import AsyncSessionLocal
        from app.models.stock import Stock
        from sqlalchemy import select

        async with AsyncSessionLocal() as session:
            query = select(Stock).where(Stock.code == stock_code)
            result = await session.execute(query)
            return result.scalar_one_or_none()