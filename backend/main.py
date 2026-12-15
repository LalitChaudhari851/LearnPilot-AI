"""LearnPilot AI — FastAPI application entry point.

Phase 6: Evaluation & Simulation Layer
- Synthetic student generation
- Learning simulation engine
- ML model evaluation & visualization
"""

import time
from collections import defaultdict

from fastapi import FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.api.routes import router
from backend.auth.auth_service import auth_router
from backend.db.database import Base, engine
from backend.db import models as _db_models  # noqa: F401  — ensure models are registered
from backend.auth import auth_service as _auth_models  # noqa: F401
from backend.utils.logger import get_logger, log_api_usage

logger = get_logger("learnpilot.app")

# ── App ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="LearnPilot AI Platform",
    description="Phase 7: Research & Product Upgrade Layer (Advanced ML, PyTorch, Deep RL)",
    version="7.0.0",
)


# ── Rate-Limiting Middleware ─────────────────────────────────────────

class RateLimitMiddleware:
    """Simple in-memory token-bucket rate limiter per client IP.

    Allows ``max_requests`` requests per ``window_seconds`` rolling window.
    """

    def __init__(self, app, max_requests: int = 60, window_seconds: int = 60):
        self.app = app
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.clients: dict[str, list[float]] = defaultdict(list)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()

        # Prune old timestamps
        self.clients[client_ip] = [
            ts for ts in self.clients[client_ip]
            if now - ts < self.window_seconds
        ]

        if len(self.clients[client_ip]) >= self.max_requests:
            response = Response(
                content='{"detail":"Rate limit exceeded. Try again later."}',
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                media_type="application/json",
            )
            await response(scope, receive, send)
            return

        self.clients[client_ip].append(now)
        await self.app(scope, receive, send)


app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)  # type: ignore[arg-type]

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request logging middleware ───────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = (time.time() - start) * 1000
    log_api_usage(
        endpoint=str(request.url.path),
        method=request.method,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


# ── Startup — create DB tables ───────────────────────────────────────

@app.on_event("startup")
def on_startup():
    logger.info("Creating database tables (if not exist) ...")
    Base.metadata.create_all(bind=engine)
    logger.info("LearnPilot AI v6.0.0 started — Evaluation & Simulation Layer")


# ── Routers ──────────────────────────────────────────────────────────

app.include_router(auth_router)
app.include_router(router)

# Serve React frontend static files if built
frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/app", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")


# ── Root endpoints ───────────────────────────────────────────────────

@app.get("/")
def home():
    return {
        "message": "LearnPilot AI is running",
        "version": "6.0.0",
        "phase": "Evaluation & Simulation Layer",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "agents": [
            "performance", "risk", "planning",
            "intervention", "reflection",
            "teacher_analytics", "exam_strategy",
            "learning_optimizer", "tutor",
        ],
        "services": [
            "concept_graph", "student_service", "teacher_service",
            "database", "auth", "celery_jobs", "model_registry",
            "behavior_analysis", "recommendation_engine", "mastery_tracker",
            "simulation_engine", "model_evaluator",
        ],
    }
