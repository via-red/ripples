from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from typing import List, Optional
import asyncio
import networkx as nx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.schemas.ripple import RippleRequest, RippleResponse, PropagationPath
from app.services.ripple_engine import RippleEngine
from app.services.nlp_parser import NLParser
from app.core.database import get_db
from app.models.ripple import RippleAnalysis

router = APIRouter()

@router.post("/propagate", response_model=RippleResponse)
async def propagate_ripple(
    request: RippleRequest,
    background_tasks: BackgroundTasks
):
    """
    Analyze impact of an event on target stock
    """
    try:
        # Parse event text using NLP
        nlp_parser = NLParser()
        impact_vector = await nlp_parser.parse_event(request.signal_text)

        if not impact_vector:
            raise HTTPException(
                status_code=400,
                detail="Failed to parse event text"
            )

        # Initialize ripple engine
        engine = RippleEngine()

        # Propagate impacts
        result = await engine.propagate(
            signal_text=request.signal_text,
            source_impacts=impact_vector,
            target_stock=request.target_stock,
            max_hops=request.max_hops or 5,
            decay_factor=request.decay_factor or 0.62
        )

        # Store analysis in background
        background_tasks.add_task(
            engine.store_analysis,
            request.signal_text,
            request.target_stock,
            result
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error propagating ripple: {str(e)}"
        )

@router.get("/history/{stock_code}")
async def get_ripple_history(
    stock_code: str,
    limit: int = 10,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Get historical ripple analyses for a stock
    """
    try:
        # Query ripple analyses for the stock
        stmt = select(RippleAnalysis).where(
            RippleAnalysis.target_stock == stock_code
        ).order_by(
            desc(RippleAnalysis.created_at)
        ).limit(limit).offset(offset)

        result = await db.execute(stmt)
        analyses = result.scalars().all()

        # Get total count
        count_stmt = select(RippleAnalysis).where(
            RippleAnalysis.target_stock == stock_code
        )
        count_result = await db.execute(count_stmt)
        total = len(count_result.scalars().all())

        # Convert to response format
        analysis_list = []
        for analysis in analyses:
            analysis_list.append({
                "analysis_id": analysis.analysis_id,
                "signal_text": analysis.signal_text[:100] + "..." if len(analysis.signal_text) > 100 else analysis.signal_text,
                "target_stock": analysis.target_stock,
                "overall_impact": float(analysis.overall_impact),
                "confidence": float(analysis.confidence),
                "processing_time_ms": float(analysis.processing_time_ms),
                "created_at": analysis.created_at
            })

        return {
            "stock_code": stock_code,
            "analyses": analysis_list,
            "total": total,
            "limit": limit,
            "offset": offset
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving ripple history: {str(e)}"
        )

@router.get("/paths/{source_id}/{target_id}")
async def get_propagation_paths(
    source_id: str,
    target_id: str,
    max_paths: int = 3,
    max_hops: int = 5
):
    """
    Get possible propagation paths between source and target
    """
    try:
        engine = RippleEngine()
        graph = await engine.load_graph()

        if source_id not in graph:
            raise HTTPException(
                status_code=404,
                detail=f"Source node {source_id} not found in knowledge graph"
            )

        if target_id not in graph:
            raise HTTPException(
                status_code=404,
                detail=f"Target node {target_id} not found in knowledge graph"
            )

        # Find paths using NetworkX
        paths = []
        try:
            all_paths = list(nx.all_simple_paths(
                graph, source_id, target_id, cutoff=max_hops
            ))

            for path in all_paths[:max_paths]:
                # Calculate path weights and total impact
                weights = []
                total_impact = 1.0

                for i in range(len(path) - 1):
                    edge_data = graph[path[i]][path[i+1]]
                    weight = edge_data.get('weight', 0.5)
                    polarity = edge_data.get('polarity', 1)
                    weights.append(weight)
                    total_impact *= weight * polarity

                paths.append({
                    "nodes": path,
                    "weights": weights,
                    "total_impact": total_impact,
                    "hop_count": len(path) - 1
                })
        except nx.NetworkXNoPath:
            # No paths found
            pass

        return {
            "source": source_id,
            "target": target_id,
            "paths": paths,
            "max_hops": max_hops,
            "path_count": len(paths)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error finding propagation paths: {str(e)}"
        )