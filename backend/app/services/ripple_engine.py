import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional
import asyncio
import uuid
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.neo4j import Neo4jConnection
from app.core.database import AsyncSessionLocal
from app.models.ripple import RippleAnalysis
from app.schemas.ripple import RippleResponse, ImpactNode, PropagationPath


class RippleEngine:
    """Ripple propagation engine for impact analysis"""

    def __init__(self):
        self.graph = None
        self.cache = {}

    async def load_graph(self):
        """Load knowledge graph from Neo4j"""
        if self.graph is None:
            # Query graph from Neo4j
            query = """
            MATCH (source)-[r]->(target)
            RETURN source.id as source, target.id as target,
                   r.weight as weight, r.polarity as polarity, r.type as type
            """
            results = await Neo4jConnection.execute_query(query)

            # Build NetworkX graph
            self.graph = nx.DiGraph()

            for result in results:
                source = result['source']
                target = result['target']
                weight = result.get('weight', 0.5)
                polarity = result.get('polarity', 1)

                self.graph.add_edge(
                    source, target,
                    weight=weight,
                    polarity=polarity,
                    type=result.get('type', 'unknown')
                )

            # Add nodes without edges
            node_query = "MATCH (n) RETURN n.id as id, n.type as type"
            nodes = await Neo4jConnection.execute_query(node_query)
            for node in nodes:
                if node['id'] not in self.graph:
                    self.graph.add_node(node['id'], type=node.get('type'))

        return self.graph

    async def propagate(
        self,
        signal_text: str,
        source_impacts: Dict[str, float],
        target_stock: str,
        max_hops: int = 5,
        decay_factor: float = 0.62
    ) -> RippleResponse:
        """
        Propagate impacts through the knowledge graph

        Args:
            source_impacts: Dictionary of source node -> impact score (-1 to 1)
            target_stock: Target stock code
            max_hops: Maximum propagation hops
            decay_factor: Impact decay factor per hop

        Returns:
            RippleResponse object with analysis results
        """
        start_time = datetime.now()

        # Load graph
        graph = await self.load_graph()

        if target_stock not in graph:
            raise ValueError(f"Target stock {target_stock} not found in knowledge graph")

        # Initialize impact scores
        impacts = {node: 0.0 for node in graph.nodes()}

        # Set initial impacts
        for source, impact in source_impacts.items():
            if source in graph:
                impacts[source] = impact
            else:
                # Try to find closest match
                print(f"Warning: Source node {source} not found in graph")

        # Get topological order for DAG propagation
        try:
            topological_order = list(nx.topological_sort(graph))
        except nx.NetworkXUnfeasible:
            # Graph has cycles, use BFS propagation
            topological_order = list(graph.nodes())

        # Propagate impacts
        for node in topological_order:
            if abs(impacts[node]) < 0.01:
                continue

            # Get outgoing edges
            for successor in graph.successors(node):
                edge_data = graph[node][successor]
                weight = edge_data.get('weight', 0.5)
                polarity = edge_data.get('polarity', 1)

                # Calculate hop distance from nearest source to successor
                hop_distance_to_successor = self._calculate_hop_distance(
                    graph, successor, list(source_impacts.keys())
                )

                if hop_distance_to_successor > max_hops:
                    continue

                # Calculate transmitted impact
                transmitted = (
                    impacts[node] *
                    weight *
                    polarity *
                    (decay_factor ** hop_distance_to_successor)
                )

                impacts[successor] += transmitted
                # Limit impact to [-1, 1] range
                impacts[successor] = max(-1.0, min(1.0, impacts[successor]))


        # Find propagation paths
        propagation_paths = await self._find_propagation_paths(
            graph, list(source_impacts.keys()), target_stock, max_hops
        )

        # Prepare impact nodes
        impact_nodes = []
        for node_id, impact in impacts.items():
            if abs(impact) > 0.01:  # Only include significant impacts
                node_type = graph.nodes[node_id].get('type', 'unknown')
                # Limit impact score to [-1, 1] range
                limited_impact = max(-1.0, min(1.0, float(impact)))
                impact_nodes.append(
                    ImpactNode(
                        node_id=node_id,
                        node_type=node_type,
                        impact_score=limited_impact,
                        confidence=min(abs(limited_impact) * 0.8 + 0.2, 1.0),
                        description=self._generate_impact_description(node_id, limited_impact)
                    )
                )

        # Sort by absolute impact
        impact_nodes.sort(key=lambda x: abs(x.impact_score), reverse=True)

        # Calculate overall impact on target
        overall_impact = impacts.get(target_stock, 0.0)
        # Limit overall impact to [-1, 1] range
        overall_impact = max(-1.0, min(1.0, overall_impact))

        # Find top impact sources
        top_sources = []
        for source, impact in source_impacts.items():
            if source in graph:
                top_sources.append({source: float(impact)})
        top_sources.sort(key=lambda x: abs(list(x.values())[0]), reverse=True)

        # If target impact is 0 but there are propagation paths, calculate impact from paths
        if abs(overall_impact) < 0.01 and propagation_paths:
            # Use the strongest path to estimate impact
            strongest_path = propagation_paths[0]
            # Get source impact for the first node in path
            first_node = strongest_path.nodes[0]
            source_impact = source_impacts.get(first_node, 0.0)
            if abs(source_impact) > 0.01:
                # Adjust path impact by source impact and decay
                path_strength = abs(strongest_path.total_impact)
                # Direction: negative if source impact negative and path total negative
                direction = -1 if source_impact < 0 and strongest_path.total_impact < 0 else 1
                estimated_impact = abs(source_impact) * path_strength * direction
                # Limit estimated impact to [-1, 1] range
                estimated_impact = max(-1.0, min(1.0, estimated_impact))
                impacts[target_stock] = estimated_impact
                overall_impact = estimated_impact

        # Create response
        processing_time = (datetime.now() - start_time).total_seconds() * 1000


        return RippleResponse(
            analysis_id=f"ripple_{uuid.uuid4().hex[:10]}",
            signal_text=signal_text,
            target_stock=target_stock,
            overall_impact=float(overall_impact),
            confidence=self._calculate_confidence(impacts, target_stock),
            impact_nodes=impact_nodes[:20],  # Limit to top 20
            propagation_paths=propagation_paths[:5],  # Limit to top 5
            top_impact_sources=top_sources[:3],
            created_at=datetime.now(),
            processing_time_ms=processing_time
        )

    def _calculate_hop_distance(
        self,
        graph: nx.DiGraph,
        node: str,
        sources: List[str]
    ) -> int:
        """Calculate minimum hop distance from any source"""
        min_distance = float('inf')
        for source in sources:
            try:
                distance = nx.shortest_path_length(graph, source, node)
                min_distance = min(min_distance, distance)
            except nx.NetworkXNoPath:
                continue
        return min_distance if min_distance != float('inf') else 0

    async def _find_propagation_paths(
        self,
        graph: nx.DiGraph,
        sources: List[str],
        target: str,
        max_hops: int
    ) -> List[PropagationPath]:
        """Find propagation paths from sources to target"""
        paths = []

        for source in sources:
            if source not in graph or target not in graph:
                continue

            try:
                all_paths = list(nx.all_simple_paths(
                    graph, source, target, cutoff=max_hops
                ))

                for path in all_paths:
                    # Calculate path weights and total impact
                    weights = []
                    total_impact = 1.0

                    for i in range(len(path) - 1):
                        edge_data = graph[path[i]][path[i+1]]
                        weight = edge_data.get('weight', 0.5)
                        polarity = edge_data.get('polarity', 1)
                        weights.append(weight)
                        total_impact *= weight * polarity

                    paths.append(
                        PropagationPath(
                            nodes=path,
                            weights=weights,
                            total_impact=total_impact,
                            hop_count=len(path) - 1
                        )
                    )

            except nx.NetworkXNoPath:
                continue

        # Sort by absolute total impact
        paths.sort(key=lambda x: abs(x.total_impact), reverse=True)
        return paths

    def _generate_impact_description(self, node_id: str, impact: float) -> str:
        """Generate human-readable impact description"""
        if impact > 0.3:
            return f"{node_id}受到显著正向影响"
        elif impact > 0.1:
            return f"{node_id}受到适度正向影响"
        elif impact > -0.1:
            return f"{node_id}影响微弱"
        elif impact > -0.3:
            return f"{node_id}受到适度负向影响"
        else:
            return f"{node_id}受到显著负向影响"

    def _calculate_confidence(
        self,
        impacts: Dict[str, float],
        target: str
    ) -> float:
        """Calculate confidence score for the analysis"""
        target_impact = abs(impacts.get(target, 0.0))

        # Base confidence on impact magnitude
        if target_impact > 0.5:
            return 0.9
        elif target_impact > 0.3:
            return 0.7
        elif target_impact > 0.1:
            return 0.5
        else:
            return 0.3

    async def store_analysis(
        self,
        signal_text: str,
        target_stock: str,
        result: RippleResponse
    ):
        """Store analysis result in database"""
        async with AsyncSessionLocal() as session:
            try:
                # Create RippleAnalysis record
                analysis_record = RippleAnalysis(
                    analysis_id=result.analysis_id,
                    signal_text=signal_text,
                    target_stock=target_stock,
                    overall_impact=float(result.overall_impact),
                    confidence=float(result.confidence),
                    impact_nodes=[node.dict() for node in result.impact_nodes],
                    propagation_paths=[path.dict() for path in result.propagation_paths],
                    top_impact_sources=result.top_impact_sources,
                    processing_time_ms=float(result.processing_time_ms)
                )

                session.add(analysis_record)
                await session.commit()
                print(f"Stored ripple analysis {result.analysis_id} for {target_stock}")

            except Exception as e:
                await session.rollback()
                print(f"Error storing ripple analysis {result.analysis_id}: {e}")
                # Don't raise exception in background task to avoid crashing the app