from fastapi import APIRouter

from app.api.endpoints import ripple, entities, events, stocks, mcp

router = APIRouter()

router.include_router(ripple.router, prefix="/ripple", tags=["ripple"])
router.include_router(entities.router, prefix="/entities", tags=["entities"])
router.include_router(events.router, prefix="/events", tags=["events"])
router.include_router(stocks.router, prefix="/stocks", tags=["stocks"])
router.include_router(mcp.router, prefix="/mcp", tags=["mcp"])