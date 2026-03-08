"""Shared API errors and handlers."""

from typing import Any

from fastapi import FastAPI
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class APIError(Exception):
    """Base error type for consistent API responses."""

    def __init__(self, status_code: int, code: str, detail: Any):
        super().__init__(str(detail))
        self.status_code = status_code
        self.code = code
        self.detail = detail


class ConflictError(APIError):
    """A resource conflicts with existing state."""

    def __init__(self, detail: Any):
        super().__init__(409, "conflict", detail)


class InvalidStateError(APIError):
    """A request attempts an unsupported state transition."""

    def __init__(self, detail: Any):
        super().__init__(409, "invalid_state", detail)


class NotFoundError(APIError):
    """A referenced resource does not exist."""

    def __init__(self, detail: Any):
        super().__init__(404, "not_found", detail)


class UnauthorizedError(APIError):
    """A request failed authentication or signature verification."""

    def __init__(self, detail: Any):
        super().__init__(401, "unauthorized", detail)


class ValidationAPIError(APIError):
    """A request payload or field set is invalid."""

    def __init__(self, detail: Any):
        super().__init__(422, "validation_error", detail)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach shared exception handlers to the app."""

    @app.exception_handler(APIError)
    async def handle_api_error(_: Request, exc: APIError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.code, "detail": exc.detail},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"error": "validation_error", "detail": exc.errors()},
        )
