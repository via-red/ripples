from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
import asyncio

from app.schemas.ripple import RippleRequest, RippleResponse, PropagationPath
from app.services.ripple_engine import RippleEngine
from app.services.nlp_parser import NLParser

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
    offset: int = 0
):
    """
    Get historical ripple analyses for a stock
    """
    # TODO: Implement history retrieval
    return {
        "stock_code": stock_code,
        "analyses": [],
        "total": 0
    }

@router.get("/paths/{source_id}/{target_id}")
async def get_propagation_paths(
    source_id: str,
    target_id: str,
    max_paths: int = 3
):
    """
    Get possible propagation paths between source and target
    """
    # TODO: Implement path finding
    return {
        "source": source_id,
        "target": target_id,
        "paths": []
    }