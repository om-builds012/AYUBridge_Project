from collections import defaultdict, deque
from contextlib import asynccontextmanager
import time
from typing import Deque, Dict

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import admin, auth, dashboard, health, integrations, mappings, terminology
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.core.seed import seed_database
from app.core.security import decode_access_token
from app.models import ApiActivity


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Ensure tables exist (in production, Alembic migrations run prior to startup)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


settings = get_settings()

app = FastAPI(
    title="AYUBridge API — Traditional Medicine Interoperability Platform",
    description=(
        "API-based interoperability layer connecting NAMASTE and WHO ICD-11 TM2 terminology "
        "with modern EMR/EHR systems. Developed by Team CodeVeda (AISSMS IOIT) for Yukti Hackathon 2026. "
        "Note: Stores zero patient PHI and clearly distinguishes demonstration datasets from live APIs."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sliding-window rate limiter state (per client IP)
_rate_buckets: Dict[str, Deque[float]] = defaultdict(deque)


@app.middleware("http")
async def security_and_activity_middleware(request: Request, call_next):
    now = time.time()
    client_ip = request.client.host if request.client else "unknown"
    limit = settings.RATE_LIMIT_PER_MINUTE

    # Skip rate limiting for OpenAPI docs & static health checks if needed, apply to /api/*
    if request.url.path.startswith(settings.API_V1_PREFIX) and limit > 0:
        bucket = _rate_buckets[client_ip]
        while bucket and now - bucket[0] > 60.0:
            bucket.popleft()
        if len(bucket) >= limit:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "rate_limit_exceeded",
                    "detail": f"Rate limit exceeded ({limit} requests/minute). Please retry shortly.",
                },
            )
        bucket.append(now)

    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = int((time.perf_counter() - start) * 1000)

    # Record API telemetry asynchronously-safe inside short session
    if request.url.path.startswith(settings.API_V1_PREFIX):
        user_id = None
        auth_header = request.headers.get("authorization", "")
        if auth_header.lower().startswith("bearer "):
            try:
                claims = decode_access_token(auth_header.split(" ", 1)[1])
                raw_uid = claims.get("uid")
                if isinstance(raw_uid, int):
                    user_id = raw_uid
            except Exception:
                user_id = None
        db = SessionLocal()
        try:
            db.add(
                ApiActivity(
                    user_id=user_id,
                    method=request.method,
                    path=request.url.path[:255],
                    status_code=response.status_code,
                    latency_ms=elapsed_ms,
                    client_ip=client_ip[:64],
                    user_agent=request.headers.get("user-agent", "")[:255],
                )
            )
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

    # Security response headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "validation_error",
            "detail": "Request input validation failed.",
            "errors": exc.errors(),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, _exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "internal_server_error",
            "detail": "An unexpected internal error occurred. Sensitive details have been withheld.",
        },
    )


# Register API routers under /api
app.include_router(health.router, prefix=settings.API_V1_PREFIX)
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX)
app.include_router(terminology.router, prefix=settings.API_V1_PREFIX)
app.include_router(mappings.router, prefix=settings.API_V1_PREFIX)
app.include_router(integrations.router, prefix=settings.API_V1_PREFIX)
app.include_router(admin.router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Root"])
def root():
    return {
        "name": "AYUBridge",
        "tagline": "Bridging Traditional Indian Medicine with Digital Healthcare",
        "team": "Team CodeVeda · AISSMS IOIT",
        "docs_url": "/docs",
        "health_url": f"{settings.API_V1_PREFIX}/health",
    }
