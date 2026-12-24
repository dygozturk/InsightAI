from tempfile import SpooledTemporaryFile

from fastapi.responses import JSONResponse

from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Scope, Receive, Send

from backend.api.schemas import ErrorResponse
from backend.data_loader import MAX_FILE_SIZE_BYTES


MULTIPART_OVERHEAD_BYTES = 1024 * 1024

MAX_REQUEST_SIZE_BYTES = (
    MAX_FILE_SIZE_BYTES
    + MULTIPART_OVERHEAD_BYTES
)

SPOOL_MEMORY_LIMIT = 1024 * 1024
REPLAY_CHUNK_SIZE = 1024 * 1024


def request_error(
    status_code: int,
    code: str,
    detail: str,
) -> JSONResponse:

    error = ErrorResponse(
        code=code,
        detail=detail,
    )

    return JSONResponse(
        status_code=status_code,
        content=error.model_dump(),
    )


class RequestSizeMiddleware:

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ):
        if (
            scope["type"] != "http"
            or scope.get("method") != "POST"
            or scope.get("path") not in {
                "/analysis/upload",
                "/analysis/query",
            }
        ):
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        content_length = headers.get("content-length")

        if content_length is not None:
            try:
                declared_size = int(content_length)

                if declared_size < 0:
                    raise ValueError("Negative length.")

            except ValueError:
                response = request_error(
                    400,
                    "bad_request",
                    "Invalid Content-Length.",
                )

                await response(scope, receive, send)
                return

            if declared_size > MAX_REQUEST_SIZE_BYTES:
                response = request_error(
                    413,
                    "payload_too_large",
                    "Request size exceeds limit.",
                )

                await response(scope, receive, send)
                return

        with SpooledTemporaryFile(
            max_size=SPOOL_MEMORY_LIMIT,
            mode="w+b",
        ) as body_file:

            total_size = 0

            while True:
                message = await receive()

                if message["type"] == "http.disconnect":
                    return

                chunk = message.get("body", b"")

                total_size += len(chunk)

                if total_size > MAX_REQUEST_SIZE_BYTES:
                    response = request_error(
                        413,
                        "payload_too_large",
                        "Request size exceeds limit.",
                    )

                    await response(scope, receive, send)
                    return

                await run_in_threadpool(
                    body_file.write,
                    chunk,
                )

                if not message.get("more_body", False):
                    break

            await run_in_threadpool(body_file.seek, 0)

            remaining = total_size
            body_complete = False

            async def replay_receive():
                nonlocal remaining, body_complete

                if body_complete:
                    return await receive()

                chunk = await run_in_threadpool(
                    body_file.read,
                    min(REPLAY_CHUNK_SIZE, remaining),
                )

                remaining -= len(chunk)

                body_complete = remaining == 0

                return {
                    "type": "http.request",
                    "body": chunk,
                    "more_body": not body_complete,
                }

            await self.app(
                scope,
                replay_receive,
                send,
            )
