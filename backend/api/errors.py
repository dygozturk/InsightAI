import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from starlette.exceptions import HTTPException

from backend.api.schemas import ErrorResponse

logger = logging.getLogger(__name__)

HTTP_ERROR_CODES = {
    400: "bad_request",
    404: "not_found",
    405: "method_not_allowed",
    413: "payload_too_large",
    415: "unsupported_media_type",
    422: "unprocessable_entity",
}


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:

    if exc.status_code >= 500:
        if exc.status_code == 500:
            code = "internal_server_error"
            detail = "Internal server error."
        else:
            code = "server_error"
            detail = "Server error."

    else:
        code = HTTP_ERROR_CODES.get(
            exc.status_code,
            "http_error",
        )

        detail = (
            exc.detail
            if isinstance(exc.detail, str) and exc.detail.strip()
            else "HTTP request failed."
        )

    error = ErrorResponse(
        code=code,
        detail=detail,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=error.model_dump(),
        headers=exc.headers,
    )

async def request_validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:

    error = ErrorResponse(
        code="request_validation_error",
        detail="Request validation failed.",
    )

    return JSONResponse(
        status_code=422,
        content=error.model_dump(),
    )

async def internal_server_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:

    logger.error(
        "Unhandled API exception: %s",
        type(exc).__name__,
    )

    error = ErrorResponse(
        code="internal_server_error",
        detail="Internal server error.",
    )

    return JSONResponse(
        status_code=500,
        content=error.model_dump(),
    )
