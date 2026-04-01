from typing import List, Optional, Dict
from datetime import datetime, timedelta
import uuid
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_

from app.schemas.event import EventCreate, EventResponse, EventImpact, EventStats, TrendingEvent
from app.services.ripple_engine import RippleEngine
from app.services.nlp_parser import NLParser
from app.models.event import Event, EventImpact as EventImpactModel
from app.models.stock import StockImpact


class EventService:
    """Service for managing events and their analyses"""

    def __init__(self):
        self.ripple_engine = RippleEngine()
        self.nlp_parser = NLParser()

    async def get_events(
        self,
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        event_type: Optional[str] = None,
        source: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[EventResponse]:
        """
        Get events with filters
        """
        try:
            # Build query
            stmt = select(Event)

            # Apply filters
            filters = []
            if start_date:
                filters.append(Event.published_at >= start_date)
            if end_date:
                filters.append(Event.published_at <= end_date)
            if event_type:
                filters.append(Event.event_type == event_type)
            if source:
                filters.append(Event.source == source)

            if filters:
                stmt = stmt.where(and_(*filters))

            # Add ordering and pagination
            stmt = stmt.order_by(desc(Event.published_at)).limit(limit).offset(offset)

            result = await db.execute(stmt)
            events = result.scalars().all()

            # Convert to response schema
            event_responses = []
            for event in events:
                event_responses.append(EventResponse(
                    id=str(event.id),
                    title=event.title,
                    content=event.content,
                    event_type=event.event_type,
                    source=event.source,
                    source_url=event.source_url,
                    published_at=event.published_at,
                    created_at=event.created_at,
                    updated_at=event.updated_at,
                    tags=event.tags or [],
                    meta_data=event.meta_data or {},
                    analysis_status=event.analysis_status,
                    analysis_completed_at=event.analysis_completed_at,
                    impact_count=event.impact_count
                ))

            return event_responses

        except Exception as e:
            print(f"Error getting events: {e}")
            return []

    async def create_event(self, db: AsyncSession, event: EventCreate) -> EventResponse:
        """
        Create a new event
        """
        try:
            now = datetime.now()

            # Create Event model instance
            db_event = Event(
                title=event.title,
                content=event.content,
                event_type=event.event_type.value,  # Convert enum to string
                source=event.source.value,  # Convert enum to string
                source_url=event.source_url,
                published_at=event.published_at or now,
                tags=event.tags,
                meta_data=event.meta_data,
                analysis_status="pending",
                analysis_completed_at=None,
                impact_count=0
            )

            db.add(db_event)
            await db.commit()
            await db.refresh(db_event)

            # Convert to response
            return EventResponse(
                id=str(db_event.id),
                title=db_event.title,
                content=db_event.content,
                event_type=db_event.event_type,
                source=db_event.source,
                source_url=db_event.source_url,
                published_at=db_event.published_at,
                created_at=db_event.created_at,
                updated_at=db_event.updated_at,
                tags=db_event.tags or [],
                meta_data=db_event.meta_data or {},
                analysis_status=db_event.analysis_status,
                analysis_completed_at=db_event.analysis_completed_at,
                impact_count=db_event.impact_count
            )

        except Exception as e:
            await db.rollback()
            print(f"Error creating event: {e}")
            # Re-raise exception to be handled by the endpoint
            raise

    async def get_event(self, db: AsyncSession, event_id: str) -> Optional[EventResponse]:
        """
        Get event by ID
        """
        try:
            # Convert string ID to UUID
            try:
                event_uuid = uuid.UUID(event_id)
            except ValueError:
                # If not a valid UUID, try to find by custom ID format
                stmt = select(Event).where(Event.id == event_id)
                result = await db.execute(stmt)
                event = result.scalar_one_or_none()

                if not event:
                    return None

            # Query by UUID
            stmt = select(Event).where(Event.id == event_uuid)
            result = await db.execute(stmt)
            event = result.scalar_one_or_none()

            if not event:
                return None

            # Convert to response
            return EventResponse(
                id=str(event.id),
                title=event.title,
                content=event.content,
                event_type=event.event_type,
                source=event.source,
                source_url=event.source_url,
                published_at=event.published_at,
                created_at=event.created_at,
                updated_at=event.updated_at,
                tags=event.tags or [],
                meta_data=event.meta_data or {},
                analysis_status=event.analysis_status,
                analysis_completed_at=event.analysis_completed_at,
                impact_count=event.impact_count
            )

        except Exception as e:
            print(f"Error getting event {event_id}: {e}")
            return None

    async def analyze_event_impact(self, event_id: str):
        """
        Analyze impact of an event on all related entities
        """
        # This method is called in background tasks and needs its own database session
        from app.core.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            try:
                # Get event from database
                event = await self.get_event(db, event_id)
                if not event:
                    print(f"Event {event_id} not found")
                    return

                # Update analysis status
                await self.update_event_analysis_status(
                    db, event_id, "processing"
                )

                # Parse event content
                impact_vector = await self.nlp_parser.parse_event(event.content)

                if not impact_vector:
                    print(f"Failed to parse event {event_id}")
                    await self.update_event_analysis_status(
                        db, event_id, "failed", "Failed to parse event content"
                    )
                    return

                print(f"Parsed impact vector for event {event_id}: {impact_vector}")

                # Initialize ripple engine
                ripple_engine = RippleEngine()

                # For each impacted entity in the vector, propagate to related stocks
                # This is a simplified implementation - in reality, we'd need to
                # identify which stocks are related to the impacted entities

                # For now, let's just store the impact vector as event impacts
                for entity_id, impact_score in impact_vector.items():
                    # Store event impact
                    event_impact = EventImpact(
                        event_id=event_id,
                        target_entity=entity_id,
                        target_type="entity",  # Would need to determine actual type
                        impact_score=impact_score,
                        confidence=0.7,  # Default confidence
                        propagation_path=[entity_id],
                        hop_count=0,
                        calculated_at=datetime.now()
                    )

                    await self.store_event_impact(db, event_impact)

                # Update analysis status to completed
                await self.update_event_analysis_status(
                    db, event_id, "completed"
                )

                print(f"Completed analysis for event {event_id}")

            except Exception as e:
                print(f"Error analyzing event {event_id}: {e}")
                try:
                    await self.update_event_analysis_status(
                        db, event_id, "failed", str(e)
                    )
                except:
                    pass

    async def get_event_impacts(self, db: AsyncSession, event_id: str) -> List[EventImpact]:
        """
        Get impact analysis results for an event
        """
        try:
            # Query event impacts from database
            stmt = select(EventImpactModel).where(
                EventImpactModel.event_id == event_id
            ).order_by(desc(EventImpactModel.impact_score))

            result = await db.execute(stmt)
            impact_models = result.scalars().all()

            # Convert to response schema
            impacts = []
            for imp in impact_models:
                impacts.append(EventImpact(
                    event_id=str(imp.event_id),
                    target_entity=imp.target_entity,
                    target_type=imp.target_type,
                    impact_score=float(imp.impact_score),
                    confidence=float(imp.confidence),
                    propagation_path=imp.propagation_path or [],
                    hop_count=imp.hop_count,
                    calculated_at=imp.calculated_at
                ))

            return impacts

        except Exception as e:
            print(f"Error getting event impacts for {event_id}: {e}")
            return []

    async def get_source_stats(self, db: AsyncSession, days: int = 30) -> EventStats:
        """
        Get statistics about event sources
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)

            # Base query for events in time period
            base_stmt = select(Event).where(
                Event.published_at >= cutoff_date
            )

            # Get total events
            total_result = await db.execute(select(func.count()).select_from(base_stmt.subquery()))
            total_events = total_result.scalar() or 0

            # Get events by type
            type_stmt = select(Event.event_type, func.count(Event.id)).where(
                Event.published_at >= cutoff_date
            ).group_by(Event.event_type)

            type_result = await db.execute(type_stmt)
            events_by_type = {row[0]: row[1] for row in type_result.all()}

            # Get events by source
            source_stmt = select(Event.source, func.count(Event.id)).where(
                Event.published_at >= cutoff_date
            ).group_by(Event.source)

            source_result = await db.execute(source_stmt)
            events_by_source = {row[0]: row[1] for row in source_result.all()}

            # Get events by day
            day_stmt = select(
                func.date(Event.published_at).label('day'),
                func.count(Event.id)
            ).where(
                Event.published_at >= cutoff_date
            ).group_by(func.date(Event.published_at))

            day_result = await db.execute(day_stmt)
            events_by_day = {str(row[0]): row[1] for row in day_result.all()}

            # Get average impact score (from event impacts)
            avg_impact_stmt = select(func.avg(EventImpactModel.impact_score)).where(
                EventImpactModel.calculated_at >= cutoff_date
            )
            avg_impact_result = await db.execute(avg_impact_stmt)
            avg_impact_score = float(avg_impact_result.scalar() or 0.0)

            # Get most impactful event (simplified - event with highest absolute impact)
            impactful_event_stmt = select(
                EventImpactModel.event_id,
                func.max(func.abs(EventImpactModel.impact_score))
            ).where(
                EventImpactModel.calculated_at >= cutoff_date
            ).group_by(EventImpactModel.event_id).order_by(
                desc(func.max(func.abs(EventImpactModel.impact_score)))
            ).limit(1)

            impactful_event_result = await db.execute(impactful_event_stmt)
            impactful_event_row = impactful_event_result.first()

            most_impactful_event = None
            if impactful_event_row:
                event_id = impactful_event_row[0]
                # Get event details
                event_stmt = select(Event).where(Event.id == event_id)
                event_result = await db.execute(event_stmt)
                event = event_result.scalar_one_or_none()

                if event:
                    most_impactful_event = {
                        "id": str(event.id),
                        "title": event.title,
                        "impact_score": impactful_event_row[1]
                    }

            return EventStats(
                total_events=total_events,
                events_by_type=events_by_type,
                events_by_source=events_by_source,
                events_by_day=events_by_day,
                avg_impact_score=avg_impact_score,
                most_impactful_event=most_impactful_event
            )

        except Exception as e:
            print(f"Error getting source stats: {e}")
            return EventStats(
                total_events=0,
                events_by_type={},
                events_by_source={},
                events_by_day={},
                avg_impact_score=0.0,
                most_impactful_event=None
            )

    async def get_trending_events(self, db: AsyncSession, hours: int = 24) -> List[TrendingEvent]:
        """
        Get trending events in recent hours
        """
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)

            # Query events in time period with impact counts
            # This is a simplified trending algorithm based on impact count and recency
            stmt = select(
                Event,
                func.count(EventImpactModel.id).label('impact_count'),
                func.avg(func.abs(EventImpactModel.impact_score)).label('avg_impact_score')
            ).join(
                EventImpactModel, Event.id == EventImpactModel.event_id, isouter=True
            ).where(
                Event.published_at >= cutoff_time
            ).group_by(Event.id).order_by(
                desc(Event.published_at),
                desc('impact_count')
            ).limit(10)

            result = await db.execute(stmt)
            rows = result.all()

            trending_events = []
            for row in rows:
                event = row[0]
                impact_count = row[1] or 0
                avg_impact_score = float(row[2] or 0.0)

                # Simple trending score based on recency and impact
                hours_ago = (datetime.now() - event.published_at).total_seconds() / 3600
                recency_score = max(0, 1 - (hours_ago / hours))
                trending_score = recency_score * (1 + avg_impact_score) * (1 + min(impact_count, 10) / 10)

                trending_events.append(TrendingEvent(
                    event_id=str(event.id),
                    title=event.title,
                    event_type=event.event_type,
                    source=event.source,
                    mention_count=impact_count,  # Using impact count as proxy for mentions
                    avg_impact_score=avg_impact_score,
                    trending_score=trending_score
                ))

            # Sort by trending score
            trending_events.sort(key=lambda x: x.trending_score, reverse=True)

            return trending_events[:5]  # Return top 5

        except Exception as e:
            print(f"Error getting trending events: {e}")
            return []

    async def update_event_analysis_status(
        self,
        db: AsyncSession,
        event_id: str,
        status: str,
        error_message: Optional[str] = None
    ):
        """
        Update event analysis status
        """
        try:
            # Convert string ID to UUID
            try:
                event_uuid = uuid.UUID(event_id)
            except ValueError:
                # Try to find event by string ID
                stmt = select(Event).where(Event.id == event_id)
                result = await db.execute(stmt)
                event = result.scalar_one_or_none()

                if not event:
                    print(f"Event {event_id} not found for status update")
                    return

                event_uuid = event.id

            # Update event
            stmt = select(Event).where(Event.id == event_uuid)
            result = await db.execute(stmt)
            event = result.scalar_one_or_none()

            if not event:
                print(f"Event {event_id} not found for status update")
                return

            event.analysis_status = status

            if status == "completed":
                event.analysis_completed_at = datetime.now()
            elif status == "failed":
                # Store error message in metadata
                if error_message:
                    meta = event.meta_data or {}
                    meta["error"] = error_message
                    event.meta_data = meta

            await db.commit()
            print(f"Updated event {event_id} status to {status}")

        except Exception as e:
            await db.rollback()
            print(f"Error updating event status for {event_id}: {e}")

    async def store_event_impact(self, db: AsyncSession, impact: EventImpact):
        """
        Store event impact result
        """
        try:
            # Convert event_id string to UUID
            try:
                event_uuid = uuid.UUID(impact.event_id)
            except ValueError:
                # If not a valid UUID, try to find event by string ID
                stmt = select(Event).where(Event.id == impact.event_id)
                result = await db.execute(stmt)
                event = result.scalar_one_or_none()

                if not event:
                    print(f"Event {impact.event_id} not found for storing impact")
                    return

                event_uuid = event.id

            # Create EventImpact model instance
            db_impact = EventImpactModel(
                event_id=event_uuid,
                target_entity=impact.target_entity,
                target_type=impact.target_type,
                impact_score=impact.impact_score,
                confidence=impact.confidence,
                propagation_path=impact.propagation_path,
                hop_count=impact.hop_count,
                calculated_at=impact.calculated_at or datetime.now()
            )

            db.add(db_impact)

            # Update event's impact count
            stmt = select(Event).where(Event.id == event_uuid)
            result = await db.execute(stmt)
            event = result.scalar_one_or_none()

            if event:
                event.impact_count = (event.impact_count or 0) + 1

            await db.commit()

        except Exception as e:
            await db.rollback()
            print(f"Error storing event impact: {e}")