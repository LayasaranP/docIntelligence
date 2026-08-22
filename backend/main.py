from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# ------------------------------------------------------------------
# ENVIRONMENT
# ------------------------------------------------------------------

load_dotenv()


def get_bool_env(
    name: str,
    default: bool = False,
) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def get_int_env(
    name: str,
    default: int,
) -> int:
    value = os.getenv(name)

    if value is None:
        return default

    try:
        return int(value)
    except ValueError as exc:
        raise RuntimeError(
            f"Environment variable {name} must be an integer."
        ) from exc


# ------------------------------------------------------------------
# APPLICATION SETTINGS
# ------------------------------------------------------------------

APP_NAME = os.getenv(
    "APP_NAME",
    "Document Intelligence API",
)

APP_VERSION = os.getenv(
    "APP_VERSION",
    "1.0.0",
)

APP_ENV = os.getenv(
    "ENV",
    "production",
).strip().lower()

HOST = os.getenv(
    "HOST",
    "0.0.0.0",
)

PORT = get_int_env(
    "PORT",
    8000,
)

DOCS_ENABLED = get_bool_env(
    "ENABLE_DOCS",
    APP_ENV != "production",
)

CORS_ORIGINS_RAW = os.getenv(
    "CORS_ORIGINS",
    "",
)

if CORS_ORIGINS_RAW.strip():
    ALLOWED_ORIGINS = [
        origin.strip()
        for origin in CORS_ORIGINS_RAW.split(",")
        if origin.strip()
    ]
else:
    ALLOWED_ORIGINS = []


# ------------------------------------------------------------------
# API ROUTERS
# ------------------------------------------------------------------

from api.register_user import register_user_router
from api.verify_user import verify_user_router
from api.generate_apikey import generate_api_key_router
from api.delete_user_api_key import delete_api_key_router
from api.get_user_keys import get_keys_router
from api.get_file_info import file_info_router
from api.upload_document import document_router
from api.get_document import get_document_router
from api.retrieved_response import retriever_router


# ------------------------------------------------------------------
# APPLICATION LIFESPAN
# ------------------------------------------------------------------

@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    """
    Application startup/shutdown lifecycle.

    Keep this function for initialization and cleanup of resources
    that genuinely belong to the application lifecycle.
    """

    # --------------------------------------------------------------
    # STARTUP
    # --------------------------------------------------------------

    app.state.environment = APP_ENV

    # Add database/client initialization here later if needed.
    #
    # Example:
    # app.state.mongo_client = create_mongo_client(...)
    # app.state.qdrant_client = create_qdrant_client(...)

    try:
        yield

    finally:
        # ----------------------------------------------------------
        # SHUTDOWN
        # ----------------------------------------------------------

        # Close application-level resources here.
        #
        # Example:
        # await app.state.mongo_client.close()
        # await app.state.qdrant_client.close()

        pass


# ------------------------------------------------------------------
# FASTAPI APPLICATION
# ------------------------------------------------------------------

app = FastAPI(
    title=APP_NAME,
    description=(
        "Production API for document intelligence, "
        "PDF ingestion, and Agentic RAG retrieval."
    ),
    version=APP_VERSION,
    lifespan=lifespan,

    # Swagger/ReDoc should generally be disabled in production
    # unless explicitly enabled.
    docs_url="/docs" if DOCS_ENABLED else None,
    redoc_url="/redoc" if DOCS_ENABLED else None,
    openapi_url="/openapi.json" if DOCS_ENABLED else None,
)


# ------------------------------------------------------------------
# CORS
# ------------------------------------------------------------------

if ALLOWED_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "X-API-KEY",
        ],
        expose_headers=[],
        max_age=600,
    )


# ------------------------------------------------------------------
# GLOBAL EXCEPTION HANDLER
# ------------------------------------------------------------------

@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
):
    """
    Prevent internal exception details from being exposed to clients.
    """

    # Do not return str(exc) in production.
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": (
                "An unexpected error occurred while processing "
                "your request."
            ),
        },
    )


# ------------------------------------------------------------------
# HEALTH / READINESS
# ------------------------------------------------------------------

@app.get(
    "/",
    tags=["Health"],
    status_code=status.HTTP_200_OK,
)
async def root():
    return {
        "status": "online",
        "service": APP_NAME,
        "version": APP_VERSION,
        "environment": APP_ENV,
    }


@app.get(
    "/health",
    tags=["Health"],
    status_code=status.HTTP_200_OK,
)
async def health_check():
    """
    Liveness endpoint.

    This should remain lightweight and should not perform expensive
    database or LLM operations.
    """

    return {
        "status": "healthy",
    }


@app.get(
    "/ready",
    tags=["Health"],
    status_code=status.HTTP_200_OK,
)
async def readiness_check():
    """
    Readiness endpoint.

    Expand this later to verify MongoDB, Qdrant, S3, etc.
    """

    return {
        "status": "ready",
    }


# ------------------------------------------------------------------
# ROUTERS
# ------------------------------------------------------------------

# Authentication
app.include_router(
    register_user_router,
    tags=["Authentication"],
)

app.include_router(
    verify_user_router,
    tags=["Authentication"],
)


# API key management
app.include_router(
    generate_api_key_router,
)

app.include_router(
    delete_api_key_router,
)

app.include_router(
    get_keys_router,
)


# Document management / ingestion
app.include_router(
    file_info_router,
)

app.include_router(
    document_router,
)

app.include_router(
    get_document_router,
)


# RAG / AI
app.include_router(
    retriever_router,
)


# ------------------------------------------------------------------
# LOCAL DEVELOPMENT ENTRYPOINT
# ------------------------------------------------------------------

if __name__ == "__main__":
    # Never enable reload automatically for production.
    reload_enabled = (
        APP_ENV == "development"
    )

    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=reload_enabled,
        access_log=True,
    )