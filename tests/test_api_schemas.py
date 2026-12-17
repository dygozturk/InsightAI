import pytest

from pydantic import ValidationError

from backend.api.schemas import HealthResponse


def test_valid_health_response():
    response = HealthResponse(
        status="healthy",
        service="InsightAI API",
    )

    assert response.model_dump() == {
        "status": "healthy",
        "service": "InsightAI API",
    }


@pytest.mark.parametrize(
    "payload",
    [
        {"status": "invalid", "service": "InsightAI API"},
        {"status": "healthy"},
        {"service": "InsightAI API"},
        {"status": "healthy", "service": ""},
        {"status": "healthy", "service": 123},
        {
            "status": "healthy",
            "service": "InsightAI API",
            "extra": "unexpected",
        },
    ],
)
def test_invalid_health_response(payload):
    with pytest.raises(ValidationError):
        HealthResponse.model_validate(payload)
