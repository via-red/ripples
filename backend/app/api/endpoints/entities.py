from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from app.core.neo4j import Neo4jConnection

router = APIRouter()

@router.get("/")
async def get_entities(
    type_filter: Optional[str] = Query(None, description="Filter by entity type"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """
    Get entities from knowledge graph
    """
    try:
        if type_filter:
            query = """
            MATCH (n)
            WHERE n.type = $type
            RETURN n.id as id, n.type as type, n.name as name,
                   n.description as description, labels(n) as labels
            SKIP $offset LIMIT $limit
            """
            params = {"type": type_filter, "offset": offset, "limit": limit}
        else:
            query = """
            MATCH (n)
            RETURN n.id as id, n.type as type, n.name as name,
                   n.description as description, labels(n) as labels
            SKIP $offset LIMIT $limit
            """
            params = {"offset": offset, "limit": limit}

        results = await Neo4jConnection.execute_query(query, params)

        # Get total count
        if type_filter:
            count_query = "MATCH (n) WHERE n.type = $type RETURN count(n) as total"
        else:
            count_query = "MATCH (n) RETURN count(n) as total"

        count_result = await Neo4jConnection.execute_query(count_query, {"type": type_filter})
        total = count_result[0]['total'] if count_result else 0

        return {
            "entities": results,
            "pagination": {
                "total": total,
                "limit": limit,
                "offset": offset
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching entities: {str(e)}"
        )

@router.get("/{entity_id}")
async def get_entity_detail(entity_id: str):
    """
    Get detailed information about an entity
    """
    try:
        # Get entity details
        query = """
        MATCH (n {id: $id})
        RETURN n.id as id, n.type as type, n.name as name,
               n.description as description, n.metadata as metadata,
               labels(n) as labels
        """
        entity_result = await Neo4jConnection.execute_query(query, {"id": entity_id})

        if not entity_result:
            raise HTTPException(status_code=404, detail="Entity not found")

        entity = entity_result[0]

        # Get connected entities
        connections_query = """
        MATCH (n {id: $id})-[r]-(connected)
        RETURN type(r) as relationship_type,
               connected.id as connected_id,
               connected.type as connected_type,
               connected.name as connected_name,
               r.weight as weight, r.polarity as polarity
        ORDER BY abs(r.weight) DESC
        """
        connections = await Neo4jConnection.execute_query(
            connections_query, {"id": entity_id}
        )

        # Group connections by type
        incoming = []
        outgoing = []

        for conn in connections:
            connection_info = {
                "entity_id": conn["connected_id"],
                "entity_type": conn["connected_type"],
                "entity_name": conn.get("connected_name"),
                "relationship": conn["relationship_type"],
                "weight": conn.get("weight"),
                "polarity": conn.get("polarity")
            }

            # Determine direction (simplified - assumes direction from query)
            outgoing.append(connection_info)

        return {
            "entity": entity,
            "connections": {
                "outgoing": outgoing,
                "incoming": incoming
            },
            "metrics": {
                "degree": len(outgoing) + len(incoming),
                "out_degree": len(outgoing),
                "in_degree": len(incoming)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching entity details: {str(e)}"
        )

@router.get("/{entity_id}/neighbors")
async def get_entity_neighbors(
    entity_id: str,
    depth: int = Query(1, ge=1, le=3)
):
    """
    Get entity neighbors up to specified depth
    """
    try:
        query = """
        MATCH path = (start {id: $id})-[*1..$depth]-(neighbor)
        WHERE start <> neighbor
        RETURN DISTINCT neighbor.id as id,
               neighbor.type as type,
               neighbor.name as name,
               length(path) as distance
        ORDER BY distance, id
        """
        params = {"id": entity_id, "depth": depth}

        results = await Neo4jConnection.execute_query(query, params)

        # Group by distance
        neighbors_by_distance = {}
        for result in results:
            distance = result["distance"]
            if distance not in neighbors_by_distance:
                neighbors_by_distance[distance] = []
            neighbors_by_distance[distance].append({
                "id": result["id"],
                "type": result["type"],
                "name": result.get("name")
            })

        return {
            "entity_id": entity_id,
            "neighbors_by_distance": neighbors_by_distance,
            "total_neighbors": len(results)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching neighbors: {str(e)}"
        )

@router.get("/search/{query}")
async def search_entities(
    query: str,
    limit: int = Query(20, ge=1, le=100)
):
    """
    Search entities by name or description
    """
    try:
        search_query = """
        MATCH (n)
        WHERE n.id CONTAINS $query
           OR n.name CONTAINS $query
           OR n.description CONTAINS $query
        RETURN n.id as id, n.type as type, n.name as name,
               n.description as description, labels(n) as labels
        LIMIT $limit
        """
        params = {"query": query, "limit": limit}

        results = await Neo4jConnection.execute_query(search_query, params)

        return {
            "query": query,
            "results": results,
            "count": len(results)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching entities: {str(e)}"
        )