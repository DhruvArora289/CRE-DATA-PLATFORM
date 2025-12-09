# app/main.py
import asyncio
import signal
import uuid
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.logging import get_logger
from app.db.session import engine
from app.db.models import Base
from app.api.v1 import loans as loans_router, lenders as lenders_router, health as health_router

settings = get_settings()
logger = get_logger("app")


# ---------------------------------------------------------
# Request ID middleware
# ---------------------------------------------------------
class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable):
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response


# ---------------------------------------------------------
# FastAPI app factory
# ---------------------------------------------------------
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="0.1.0",
        description="CRE Data Platform — ETL + API (demo)",
        debug=settings.DEBUG,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.DEBUG else ["https://your-frontend.example.com"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request ID middleware
    app.add_middleware(RequestIDMiddleware)

    # Include routers
    app.include_router(health_router.router, prefix="/api")
    app.include_router(lenders_router.router, prefix="/api")
    app.include_router(loans_router.router, prefix="/api")

    # Lifecycle events
    register_lifecycle_events(app)

    return app


# ---------------------------------------------------------
# Database initialization (SYNC)
# ---------------------------------------------------------
def init_db_sync():
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created/verified successfully")
    except Exception as exc:
        logger.error("Failed to create DB tables")
        logger.exception(exc)


# ---------------------------------------------------------
# Lifecycle events
# ---------------------------------------------------------
def register_lifecycle_events(app: FastAPI):
    etl_task_name = "etl_task"

    @app.on_event("startup")
    async def _startup():
        logger.info("Application startup - initializing DB and components")

        # --- SYNC DB INIT ---
        init_db_sync()

        # Start ETL scheduler
        if settings.FEATURE_ETL_STREAM:
            logger.info("Starting ETL scheduler background task")
            from app.etl.scheduler import ETLScheduler
            scheduler = ETLScheduler(poll_interval=10)
            task = asyncio.create_task(scheduler.start())
            app.state.etl_task = task

    @app.on_event("shutdown")
    async def _shutdown():
        logger.info("Application shutdown - cleaning up")
        task = getattr(app.state, etl_task_name, None)
        if task:
            logger.info("Cancelling ETL background task")
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                logger.info("ETL task cancelled cleanly")
            except Exception as exc:
                logger.exception("ETL task raised during cancellation", extra={"error": str(exc)})


# ---------------------------------------------------------
# Generic exception handler
# ---------------------------------------------------------
async def generic_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", None)
    logger.exception("Unhandled exception", extra={"error": str(exc), "request_id": req_id})
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": req_id},
    )


# ---------------------------------------------------------
# Create app
# ---------------------------------------------------------
app = create_app()
app.add_exception_handler(Exception, generic_exception_handler)


# ---------------------------------------------------------
# Optional: graceful shutdown when run programmatically
# ---------------------------------------------------------
def _install_signal_handlers(loop):
    try:
        loop.add_signal_handler(signal.SIGTERM, lambda: asyncio.ensure_future(_shutdown_signal()))
        loop.add_signal_handler(signal.SIGINT, lambda: asyncio.ensure_future(_shutdown_signal()))
    except NotImplementedError:
        pass

async def _shutdown_signal():
    logger.info("Received shutdown signal")
    # Safe no-op if already started
    await app.router.startup()
    await app.router.shutdown()

try:
    import asyncio as _asyncio
    _install_signal_handlers(_asyncio.get_event_loop())
except Exception:
    pass
