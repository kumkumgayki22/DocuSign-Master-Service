import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
print("PRIVATE KEY PATH =", settings.DOCUSIGN_PRIVATE_KEY_PATH)
print("FILE EXISTS =", os.path.exists(settings.DOCUSIGN_PRIVATE_KEY_PATH))
print("PRIVATE KEY =", settings.get_docusign_private_key() is not None)
from app.core.logging import setup_logging, logger
from app.api.v1.router import api_v1_router
from app.api.v1.endpoints.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan event handler for FastAPI app startup and shutdown."""
    setup_logging()
    logger.info(f"Starting {settings.APP_NAME} in {settings.ENVIRONMENT} mode...")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}...")

app = FastAPI(
    debug=True,
    title=settings.APP_NAME,
    version="1.0.0",
    description="DocuSign Master Service REST API",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Health check at both /api and /api/v1 prefix to satisfy exact specifications
app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(api_v1_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=True
    )
