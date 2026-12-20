"""Avoid caching sensitive resume data or echoing submitted fields in errors."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def install_privacy_handlers(app: FastAPI) -> None:
    @app.middleware("http")
    async def prevent_api_caching(request: Request, call_next):
        response = await call_next(request)
        if request.url.path == "/api" or request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        # Pydantic validation errors can contain the complete input value.
        return JSONResponse(
            status_code=422,
            content={"detail": "Invalid request fields."},
        )
