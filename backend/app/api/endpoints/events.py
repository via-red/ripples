from fastapi import APIRouter, HTTPException, Query, BackgroundTasks, Depends
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.event import EventCreate, EventResponse
from app.services.event_service import EventService
from app.core.database import get_db

router = APIRouter()

@router.get("/", response_model=List[EventResponse])
async def get_events(
    start_date: Optional[datetime] = Query(None, description="Start date filter"),
    end_date: Optional[datetime] = Query(None, description="End date filter"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    source: Optional[str] = Query(None, description="Filter by source"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """
    Get historical events
    """
    try:
        event_service = EventService()
        events = await event_service.get_events(
            db=db,
            start_date=start_date,
            end_date=end_date,
            event_type=event_type,
            source=source,
            limit=limit,
            offset=offset
        )
        return events
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching events: {str(e)}"
        )

@router.post("/", response_model=EventResponse)
async def create_event(
    event: EventCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new event and trigger analysis
    """
    try:
        event_service = EventService()

        # Create event record
        created_event = await event_service.create_event(db=db, event=event)

        # Trigger ripple analysis in background
        background_tasks.add_task(
            event_service.analyze_event_impact,
            created_event.id
        )

        return created_event
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating event: {str(e)}"
        )

@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get event by ID
    """
    try:
        event_service = EventService()
        event = await event_service.get_event(db=db, event_id=event_id)

        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        return event
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching event: {str(e)}"
        )

@router.get("/{event_id}/impacts")
async def get_event_impacts(
    event_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get impact analysis results for an event
    """
    try:
        event_service = EventService()
        impacts = await event_service.get_event_impacts(db=db, event_id=event_id)

        return {
            "event_id": event_id,
            "impacts": impacts,
            "total_impacts": len(impacts)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching event impacts: {str(e)}"
        )

@router.get("/sources/stats")
async def get_event_sources_stats(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db)
):
    """
    Get statistics about event sources
    """
    try:
        event_service = EventService()
        stats = await event_service.get_source_stats(db=db, days=days)

        return {
            "period_days": days,
            "stats": stats
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching source stats: {str(e)}"
        )

@router.get("/recent/trending")
async def get_trending_events(
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """
    Get trending events in recent hours
    """
    try:
        event_service = EventService()
        trending = await event_service.get_trending_events(db=db, hours=hours)

        return {
            "period_hours": hours,
            "trending_events": trending
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching trending events: {str(e)}"
        )

@router.post("/{event_id}/analyze")
async def trigger_event_analysis(
    event_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Manually trigger analysis for an event
    """
    try:
        event_service = EventService()

        # Check if event exists
        event = await event_service.get_event(db=db, event_id=event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        # Trigger analysis in background
        background_tasks.add_task(
            event_service.analyze_event_impact,
            event_id
        )

        return {
            "message": "Event analysis triggered successfully",
            "event_id": event_id
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error triggering analysis: {str(e)}"
        )