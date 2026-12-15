"""Structured JSON logging for LearnPilot AI.

Provides a JSON-formatted logger that tracks:
- **Agent decisions** — which agent ran, what it decided
- **ML predictions** — model name, input summary, output
- **API usage** — endpoint, method, status, duration

Usage
-----
::

    from backend.utils.logger import get_logger, log_agent_decision

    logger = get_logger(__name__)
    logger.info("Server started")

    log_agent_decision(
        agent="RiskAgent",
        student_id="STU001",
        decision="high",
        details={"failure_prob": 0.82},
    )
"""

import json
import logging
import sys
from datetime import datetime, timezone


# ── JSON Formatter ───────────────────────────────────────────────────

class JsonFormatter(logging.Formatter):
    """Emit each log record as a single JSON line."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # Attach any extra fields added via `extra={}` kwarg
        for key in ("agent", "student_id", "decision", "details",
                     "model", "prediction", "endpoint", "method",
                     "status_code", "duration_ms", "event_type"):
            value = getattr(record, key, None)
            if value is not None:
                log_entry[key] = value

        if record.exc_info and record.exc_info[0] is not None:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, default=str)


# ── Logger factory ───────────────────────────────────────────────────

_configured = False


def get_logger(name: str = "learnpilot") -> logging.Logger:
    """Return a JSON-formatted logger.

    The root handler is installed once; subsequent calls only create child loggers.
    """
    global _configured
    if not _configured:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logging.root.addHandler(handler)
        logging.root.setLevel(logging.INFO)
        _configured = True

    return logging.getLogger(name)


# ── Convenience helpers ──────────────────────────────────────────────

_logger = get_logger("learnpilot.events")


def log_agent_decision(
    agent: str,
    student_id: str,
    decision: str,
    details: dict | None = None,
) -> None:
    """Log an agent decision event."""
    _logger.info(
        "Agent decision recorded",
        extra={
            "event_type": "agent_decision",
            "agent": agent,
            "student_id": student_id,
            "decision": decision,
            "details": details or {},
        },
    )


def log_ml_prediction(
    model: str,
    student_id: str,
    prediction: dict,
) -> None:
    """Log an ML prediction event."""
    _logger.info(
        "ML prediction recorded",
        extra={
            "event_type": "ml_prediction",
            "model": model,
            "student_id": student_id,
            "prediction": prediction,
        },
    )


def log_api_usage(
    endpoint: str,
    method: str,
    status_code: int,
    duration_ms: float,
) -> None:
    """Log an API usage event."""
    _logger.info(
        "API request processed",
        extra={
            "event_type": "api_usage",
            "endpoint": endpoint,
            "method": method,
            "status_code": status_code,
            "duration_ms": round(duration_ms, 2),
        },
    )
