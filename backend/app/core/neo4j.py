from neo4j import AsyncGraphDatabase
from typing import Optional
import asyncio

from app.core.config import settings

class Neo4jConnection:
    """Neo4j connection manager"""

    _driver: Optional[AsyncGraphDatabase.driver] = None

    @classmethod
    async def get_driver(cls):
        """Get Neo4j driver instance"""
        if cls._driver is None:
            cls._driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
        return cls._driver

    @classmethod
    async def close(cls):
        """Close Neo4j driver"""
        if cls._driver is not None:
            await cls._driver.close()
            cls._driver = None

    @classmethod
    async def execute_query(cls, query: str, parameters: dict = None):
        """Execute a Cypher query"""
        driver = await cls.get_driver()
        async with driver.session() as session:
            result = await session.run(query, parameters)
            return await result.data()

async def init_neo4j():
    """Initialize Neo4j connection and create constraints"""
    try:
        driver = await Neo4jConnection.get_driver()
        # Test connection
        async with driver.session() as session:
            await session.run("RETURN 1")
        print("Neo4j connection established successfully")

        # Create constraints
        constraints = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Company) REQUIRE c.code IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (i:Industry) REQUIRE i.name IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Product) REQUIRE p.name IS UNIQUE",
        ]

        for constraint in constraints:
            await Neo4jConnection.execute_query(constraint)

        print("Neo4j constraints created successfully")
    except Exception as e:
        print(f"Failed to initialize Neo4j: {e}")
        raise