"""FastAPI entrypoint for LeadGen AI – Intelligent B2B Lead Discovery & Qualification Platform."""

import logging
from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.authentication.router import router as auth_router
from app.config import get_settings
from app.database.session import init_db
from app.leads_router import leads_router
from app.search_engine.router import router as search_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Initializing LeadGen AI database tables...")
    init_db()
    yield


settings = get_settings()

app = FastAPI(
    title="LeadGen AI – B2B Lead Discovery & Qualification Platform",
    version="1.0.0",
    description="Intelligent B2B prospecting platform with responsible web research, contact verification, explainable scoring, and source attribution.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(search_router)
app.include_router(leads_router)


@app.get("/api/health")
def health_check() -> Dict[str, object]:
    """Return service health and active integration mode without exposing secrets."""
    return {
        "status": "ok",
        "integrations": {
            "gemini_configured": bool(settings.gemini_api_key),
            "search_api_configured": bool(settings.search_api_key and settings.search_engine_id),
            "email_verification_api_configured": bool(settings.email_verification_api_key),
            "linkedin_api_configured": bool(settings.linkedin_access_token or settings.b2b_provider_api_key),
            "demo_fallback_enabled": settings.enable_demo_fallback,
        },
    }
