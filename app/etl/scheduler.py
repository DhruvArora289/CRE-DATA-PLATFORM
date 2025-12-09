# app/etl/scheduler.py

import asyncio
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.etl.ingest_stream import StreamIngestor
from app.etl.transform import Transformer
from app.etl.load import Loader
from app.core.logging import get_logger

logger = get_logger("scheduler")


class ETLScheduler:
    """
    Periodically runs: ingest → transform → load
    """

    def __init__(self, poll_interval: int = 10):
        self.poll_interval = poll_interval
        self.ingestor = StreamIngestor()
        self.transformer = Transformer()

    async def run_once(self):
        db: Session = SessionLocal()
        loader = Loader(db)

        logger.info("ETL cycle started")
        async for raw in self.ingestor.ingest_file("data/sample_loans.json"):
            transformed = self.transformer.transform(raw)
            if transformed:
                loader.load_record(transformed)

        logger.info("ETL cycle complete")
        db.close()

    async def start(self):
        """
        Auto-runs ETL cycle every `poll_interval` seconds.
        """
        while True:
            await self.run_once()
            await asyncio.sleep(self.poll_interval)
