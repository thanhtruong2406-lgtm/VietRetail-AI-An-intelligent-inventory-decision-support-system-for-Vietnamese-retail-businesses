from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import API_PREFIX, CONTRACT_VERSION, cors_origins
from app.core.errors import APIError
from app.repositories.research_repository import ResearchRepository
from app.routers.api import router

logger = logging.getLogger("vietretail.be08")


def create_app(repository: ResearchRepository | None = None) -> FastAPI:
    @asynccontextmanager
    async def app_lifespan(app: FastAPI):
        app.state.research_repository = repository
        app.state.research_repository_error = None
        if repository is None:
            try:
                app.state.research_repository = ResearchRepository(verify_hashes=True)
                logger.info(
                    "Research Release loaded: %s",
                    app.state.research_repository.manifest.get("research_release"),
                )
            except Exception as exc:
                app.state.research_repository_error = type(exc).__name__
                logger.exception("Research Release could not be loaded")
        yield

    app = FastAPI(
        title="VietRetail AI Backend",
        version=CONTRACT_VERSION,
        description="Historical Replay API for the frozen VietRetail AI research release.",
        lifespan=app_lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Accept"],
    )

    @app.exception_handler(APIError)
    async def api_error_handler(request: Request, exc: APIError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": {"code": exc.code, "message": exc.message}},
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(request: Request, exc: RequestValidationError):
        # Do not expose FastAPI's default list-shaped validation payload.
        return JSONResponse(
            status_code=422,
            content={
                "detail": {
                    "code": "VALIDATION_ERROR",
                    "message": "Tham số hoặc dữ liệu gửi lên không hợp lệ",
                }
            },
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception):
        logger.exception("Unhandled API error")
        return JSONResponse(
            status_code=500,
            content={
                "detail": {
                    "code": "INTERNAL_ERROR",
                    "message": "Đã xảy ra lỗi nội bộ",
                }
            },
        )

    app.include_router(router, prefix=API_PREFIX)
    return app


app = create_app()
