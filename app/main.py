import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import AsyncIterator

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from app.config import Settings, get_settings
from app.schemas import ErrorResponse, ProspectDiscoveryRequest, ProspectDiscoveryResponse
from app.services.prospect_service import ProspectService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "index.html"


@lru_cache(maxsize=1)
def _load_index_html() -> str:
    return TEMPLATE_PATH.read_text(encoding="utf-8")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logger.info("Starting %s on %s:%s", settings.app_name, settings.host, settings.port)
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title="SignalScout — Multi-Platform Prospect Discovery API",
    description=(
        "SignalScout discovers relevant public prospects across Google, LinkedIn, X, YouTube, "
        "Instagram, WhatsApp, Facebook, Email, and Threads using LLM intent understanding, "
        "authorized search APIs, profile consolidation, and contact validation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
allowed_origins = [
    origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()
]
if allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
    )
    return response


def get_prospect_service(settings: Settings = Depends(get_settings)) -> ProspectService:
    """FastAPI dependency provider for ProspectService."""
    return ProspectService(settings=settings)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    messages = "; ".join(err.get("msg", "Invalid input") for err in exc.errors())
    payload = ErrorResponse(
        success=False,
        error="Invalid request payload",
        detail=messages,
    )
    return JSONResponse(status_code=422, content=payload.model_dump())


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception("Unhandled error during request %s: %s", request.url.path, exc)
    payload = ErrorResponse(
        success=False,
        error="Internal server error",
        detail="An unexpected error occurred while processing the prospect discovery request.",
    )
    return JSONResponse(status_code=500, content=payload.model_dump())


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def root_demo_page() -> str:
    """Interactive SignalScout demo UI for the Prospect Discovery API."""
    return _load_index_html()


@app.get("/health", tags=["System"])
async def health_check(settings: Settings = Depends(get_settings)) -> dict:
    """Health check endpoint reporting service status and configured integrations."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "llm_configured": bool(
            settings.gemini_api_key or settings.openai_api_key or settings.anthropic_api_key
        ),
        "search_backends_configured": [
            name
            for name, present in (
                ("serper", bool(settings.serper_api_key)),
                ("brave", bool(settings.brave_search_api_key)),
                ("tavily", bool(settings.tavily_api_key)),
                ("google_cse", bool(settings.google_cse_api_key and settings.google_cse_cx)),
                ("youtube_data_api_v3", bool(settings.youtube_api_key)),
            )
            if present
        ],
    }


@app.post(
    "/prospect-discovery",
    response_model=ProspectDiscoveryResponse,
    responses={
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
    tags=["Prospect Discovery"],
)
async def discover_prospects(
    payload: ProspectDiscoveryRequest,
    service: ProspectService = Depends(get_prospect_service),
) -> ProspectDiscoveryResponse:
    """Discover, consolidate, validate, and rank public prospects from a natural-language query."""
    return await service.discover_prospects(payload.query)


if __name__ == "__main__":
    import uvicorn

    cfg = get_settings()
    uvicorn.run("app.main:app", host=cfg.host, port=cfg.port, reload=True)
