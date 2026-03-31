from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from app.schemas.stock import (
    StockResponse, StockImpactHistory, StockStats,
    StockScreeningRequest, StockScreeningResult
)
from app.services.stock_service import StockService

router = APIRouter()

@router.get("/", response_model=List[StockResponse])
async def get_stocks(
    market: Optional[str] = Query(None, description="Filter by market"),
    sector: Optional[str] = Query(None, description="Filter by sector"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """
    Get stocks with filters
    """
    try:
        stock_service = StockService()
        stocks = await stock_service.get_stocks(
            market=market,
            sector=sector,
            limit=limit,
            offset=offset
        )
        return stocks
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching stocks: {str(e)}"
        )

@router.get("/{stock_code}", response_model=StockResponse)
async def get_stock(stock_code: str):
    """
    Get stock by code
    """
    try:
        stock_service = StockService()
        stock = await stock_service.get_stock(stock_code)

        if not stock:
            raise HTTPException(status_code=404, detail="Stock not found")

        return stock
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching stock: {str(e)}"
        )

@router.get("/{stock_code}/impacts", response_model=List[StockImpactHistory])
async def get_stock_impacts(
    stock_code: str,
    days: int = Query(30, ge=1, le=365)
):
    """
    Get impact history for a stock
    """
    try:
        stock_service = StockService()
        impacts = await stock_service.get_stock_impacts(stock_code, days)
        return impacts
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching stock impacts: {str(e)}"
        )

@router.get("/{stock_code}/stats", response_model=StockStats)
async def get_stock_stats(stock_code: str):
    """
    Get statistics for a stock
    """
    try:
        stock_service = StockService()
        stats = await stock_service.get_stock_stats(stock_code)

        if not stats:
            raise HTTPException(status_code=404, detail="Stock stats not found")

        return stats
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching stock stats: {str(e)}"
        )

@router.get("/{stock_code}/related")
async def get_related_stocks(
    stock_code: str,
    max_distance: int = Query(2, ge=1, le=5)
):
    """
    Get stocks related through knowledge graph
    """
    try:
        stock_service = StockService()
        related = await stock_service.get_related_stocks(stock_code, max_distance)

        return {
            "stock_code": stock_code,
            "related_stocks": related,
            "total_related": len(related)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching related stocks: {str(e)}"
        )

@router.post("/screen", response_model=List[StockScreeningResult])
async def screen_stocks(request: StockScreeningRequest):
    """
    Screen stocks based on criteria
    """
    try:
        stock_service = StockService()
        results = await stock_service.screen_stocks(request)
        return results
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error screening stocks: {str(e)}"
        )

@router.get("/sector/{sector}/performance")
async def get_sector_performance(sector: str):
    """
    Get performance metrics for a sector
    """
    try:
        stock_service = StockService()
        performance = await stock_service.get_sector_performance(sector)

        return {
            "sector": sector,
            "performance": performance
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching sector performance: {str(e)}"
        )

@router.get("/market/{market}/heatmap")
async def get_market_heatmap(market: str):
    """
    Get market heatmap data
    """
    try:
        stock_service = StockService()
        heatmap = await stock_service.get_market_heatmap(market)

        return {
            "market": market,
            "heatmap": heatmap
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching market heatmap: {str(e)}"
        )

@router.get("/top/movers")
async def get_top_movers(
    period: str = Query("1d", regex="^(1d|5d|20d|60d)$"),
    limit: int = Query(20, ge=1, le=100)
):
    """
    Get top moving stocks by impact
    """
    try:
        stock_service = StockService()
        movers = await stock_service.get_top_movers(period, limit)

        return {
            "period": period,
            "top_movers": movers
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching top movers: {str(e)}"
        )