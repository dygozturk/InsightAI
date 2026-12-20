from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from starlette.exceptions import HTTPException

from backend.api.errors import (
    http_exception_handler,
    request_validation_exception_handler,
    internal_server_exception_handler,
)

from backend.api.middleware import RequestSizeMiddleware

from backend.api.routers.system import (
    router as system_router,
)

from backend.api.routers.analysis import (
    router as analysis_router,
)

from backend.api.schemas import ErrorResponse

app = FastAPI(
    title="InsightAI API",
    description="AI-powered retail data analysis platform",
    version="0.1.0",
    responses={
        500: {
            "model": ErrorResponse,
            "description": "Internal server error.",
        },
    },
)

app.add_exception_handler(
    HTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    RequestValidationError,
    request_validation_exception_handler,
)

app.add_exception_handler(
    Exception,
    internal_server_exception_handler,
)

app.add_middleware(RequestSizeMiddleware)

app.include_router(system_router)
app.include_router(analysis_router)
