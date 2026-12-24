import asyncio

import pytest
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api import middleware as middleware_module


@pytest.mark.parametrize(
    "path",
    [
        "/analysis/upload",
        "/analysis/query",
    ],
)
def test_upload_request_exceeds_limit(
    monkeypatch,
    path,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        100,
    )

    with TestClient(app) as client:
        response = client.post(
            path,
            files={
                "file": (
                    "sample.csv",
                    b"x" * 200,
                    "text/csv",
                )
            },
        )

    assert response.status_code == 413

    assert response.json() == {
        "code": "payload_too_large",
        "detail": "Request size exceeds limit.",
    }


def test_upload_request_within_limit(monkeypatch):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        4096,
    )

    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,Kalem,2,2009-12-01,10,"
        "101,United Kingdom\n"
    ).encode("utf-8")

    with TestClient(app) as client:
        response = client.post(
            "/analysis/upload",
            files={
                "file": (
                    "sample.csv",
                    content,
                    "text/csv",
                )
            },
        )

    assert response.status_code == 200

    assert response.json()["sales_metrics"][
        "total_revenue"
    ] == pytest.approx(20)


def test_health_bypasses_upload_size_limit(monkeypatch):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        0,
    )

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200

def _run_asgi_request(
    headers,
    chunks,
    disconnect_early=False,
    *,
    path="/analysis/upload",
):
    messages = []
    app_calls = []

    incoming = [
        {
            "type": "http.request",
            "body": chunk,
            "more_body": (
                index < len(chunks) - 1 or disconnect_early
            ),
        }
        for index, chunk in enumerate(chunks)
    ]

    async def receive():
        if incoming:
            return incoming.pop(0)

        return {"type": "http.disconnect"}

    async def send(message):
        messages.append(message)

    async def downstream_app(scope, receive, send):
        received_chunks = []

        while True:
            message = await receive()

            received_chunks.append(message.get("body", b""))

            if not message.get("more_body", False):
                break

        app_calls.append(received_chunks)

        assert (await receive())["type"] == "http.disconnect"

        await send({
            "type": "http.response.start",
            "status": 200,
            "headers": [],
        })

        await send({
            "type": "http.response.body",
            "body": b"".join(received_chunks),
        })

    scope = {
        "type": "http",
        "method": "POST",
        "path": path,
        "headers": headers,
    }

    middleware = middleware_module.RequestSizeMiddleware(
        downstream_app
    )

    asyncio.run(middleware(scope, receive, send))

    return messages, app_calls

@pytest.fixture(
    params=[
        "/analysis/upload",
        "/analysis/query",
    ],
)
def run_asgi_request(request):
    def run(
        headers,
        chunks,
        disconnect_early=False,
    ):
        return _run_asgi_request(
            headers,
            chunks,
            disconnect_early,
            path=request.param,
        )

    return run

@pytest.mark.parametrize("invalid_length", [b"abc", b"-1"])
def test_middleware_invalid_content_length(
    invalid_length,
    run_asgi_request,
):
    messages, app_calls = run_asgi_request(
        headers=[(b"content-length", invalid_length)],
        chunks=[b"test"],
    )

    assert messages[0]["status"] == 400
    assert app_calls == []


def test_middleware_oversized_body_without_content_length(
    monkeypatch,
    run_asgi_request,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        10,
    )

    messages, app_calls = run_asgi_request(
        headers=[],
        chunks=[b"123456", b"789012"],
    )

    assert messages[0]["status"] == 413
    assert app_calls == []


def test_middleware_underreported_content_length(
    monkeypatch,
    run_asgi_request,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        10,
    )

    messages, app_calls = run_asgi_request(
        headers=[(b"content-length", b"5")],
        chunks=[b"123456", b"789012"],
    )

    assert messages[0]["status"] == 413
    assert app_calls == []

def test_middleware_exact_size_limit(
    monkeypatch,
    run_asgi_request,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        10,
    )

    monkeypatch.setattr(
        middleware_module,
        "REPLAY_CHUNK_SIZE",
        3,
    )

    monkeypatch.setattr(
        middleware_module,
        "SPOOL_MEMORY_LIMIT",
        4,
    )

    messages, app_calls = run_asgi_request(
        headers=[(b"content-length", b"10")],
        chunks=[b"1234", b"567890"],
    )

    assert messages[0]["status"] == 200
    assert messages[1]["body"] == b"1234567890"

    assert app_calls == [
        [b"123", b"456", b"789", b"0"]
    ]


def test_middleware_empty_body(
    run_asgi_request,
):
    messages, app_calls = run_asgi_request(
        headers=[(b"content-length", b"0")],
        chunks=[b""],
    )

    assert messages[0]["status"] == 200
    assert messages[1]["body"] == b""
    assert app_calls == [[b""]]


def test_middleware_client_disconnect(
    run_asgi_request,
):
    messages, app_calls = run_asgi_request(
        headers=[],
        chunks=[b"12345"],
        disconnect_early=True,
    )

    assert messages == []
    assert app_calls == []

@pytest.mark.parametrize(
    "method,path,expected_status",
    [
        ("GET", "/analysis/upload", 405),
        ("POST", "/unknown-request-limit-test", 404),
    ],
)
def test_middleware_bypasses_other_requests(
    monkeypatch,
    method,
    path,
    expected_status,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        0,
    )

    with TestClient(app) as client:
        response = client.request(
            method,
            path,
            content=b"test",
        )

    assert response.status_code == expected_status


def test_middleware_valid_body_without_content_length(
    monkeypatch,
    run_asgi_request,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        10,
    )

    messages, app_calls = run_asgi_request(
        headers=[],
        chunks=[b"123", b"456"],
    )

    assert messages[0]["status"] == 200
    assert messages[1]["body"] == b"123456"
    assert len(app_calls) == 1
