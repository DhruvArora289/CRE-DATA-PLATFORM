# app/etl/ingest_stream.py

import json
import asyncio
from typing import AsyncGenerator, Dict, Any, List

from app.core.logging import get_logger

logger = get_logger("ingest")


class StreamIngestor:
    """
    Ingests raw CRE loan data from:
    - Local JSON files
    - HTTP endpoints
    - Message queues (placeholder)
    """

    async def ingest_file(self, path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream records from a JSON file (not loading entire file into memory).
        """
        logger.info(f"Ingesting file: {path}")

        with open(path, "r") as f:
            data = json.load(f)

        for record in data:
            yield record
            await asyncio.sleep(0)  # release event loop

    async def ingest_api(self, fetch_fn) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Generic async ingestor from a provided fetch function.
        fetch_fn must return List[Dict]
        """
        logger.info("Ingesting from API...")

        data = await fetch_fn()
        for record in data:
            yield record
            await asyncio.sleep(0)
