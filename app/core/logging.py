# app/core/logging.py
import logging
import sys
import json
from typing import Any, Dict, Optional
from app.core.config import get_settings

settings = get_settings()

# Simple JSON formatter for structured logs (keeps things readable locally)
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "ts": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        # include extra fields if provided (e.g., request_id, span_id)
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            payload.update(record.extra)
        # include exception info if present
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)

# Choose pretty text in development; JSON in staging/production
def _get_formatter():
    if settings.ENV in ("production", "staging"):
        return JsonFormatter()
    # pretty human readable formatter for local dev
    return logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

def configure_logging():
    root = logging.getLogger()
    # avoid reconfiguring if already configured in tests / container
    if root.handlers:
        return

    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    root.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    handler.setFormatter(_get_formatter())
    root.addHandler(handler)

    # reduce noise from external libs by default
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("botocore").setLevel(logging.WARNING)

    # Optional: initialize Sentry if requested
    if settings.ENABLE_SENTRY and settings.SENTRY_DSN:
        try:
            import sentry_sdk
            sentry_sdk.init(dsn=str(settings.SENTRY_DSN), environment=settings.ENV)
            root.info("Sentry initialized")
        except Exception as exc:
            root.exception("Failed to initialize Sentry: %s", exc)

# small helper to attach contextual data to logs
def get_logger(name: Optional[str] = None, **context):
    logger = logging.getLogger(name or "cre-data-platform")
    if context:
        # create adapter that will inject context into log records as `extra`
        return logging.LoggerAdapter(logger, {"extra": context})
    return logger

# configure on import (idempotent)
configure_logging()
logger = get_logger()
