import pytest

from fastapi.testclient import TestClient

from backend.api.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "service": "InsightAI API",
    }


def test_health_content_type(client):
    response = client.get("/health")

    assert response.headers["content-type"].startswith(
        "application/json"
    )


def test_health_invalid_method(client):
    response = client.post("/health")

    assert response.status_code == 405


def test_unknown_endpoint(client):
    response = client.get("/unknown-endpoint")

    assert response.status_code == 404


def test_swagger_documentation(client):
    response = client.get("/docs")

    assert response.status_code == 200
    assert "Swagger UI" in response.text


def test_openapi_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert schema["info"]["title"] == "InsightAI API"
    assert schema["info"]["version"] == "0.1.0"
    assert "get" in schema["paths"]["/health"]

def test_health_response_schema(client):
    response = client.get("/openapi.json")

    schema = response.json()

    health_schema = schema["components"]["schemas"][
        "HealthResponse"
    ]

    assert set(health_schema["required"]) == {
        "status",
        "service",
    }

    assert health_schema["additionalProperties"] is False

    response_schema = schema["paths"]["/health"]["get"][
        "responses"
    ]["200"]["content"]["application/json"]["schema"]

    assert response_schema["$ref"] == (
        "#/components/schemas/HealthResponse"
    )
