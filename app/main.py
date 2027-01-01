import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.genai import errors

from app.api.recipe_routes import router
from app.clients.gemini_client import GeminiClient
from app.core.config import get_settings
from app.core.logging_config import configure_logging
from app.services.recipe_service import RecipeService

settings = get_settings()
configure_logging(settings.log_level)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    app.state.recipe_service.client.close()


app = FastAPI(title="Smart Grocery Recipe AI", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.state.recipe_service = RecipeService(
    GeminiClient(settings), settings.suggestion_ttl_seconds
)
app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Grocery Recipe AI",
        "documentation": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    log.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(
        status_code=502,
        content={"detail": "AI service unavailable or invalid AI response"},
    )


@app.exception_handler(errors.ServerError)
async def gemini_server_error(request: Request, exc: errors.ServerError):

    log.error("Gemini API unavailable. Status: %s", exc.code)

    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "Our AI recipe service is temporarily unavailable. Please try again."
            )
        },
        headers={"Retry-After": "30"},
    )
