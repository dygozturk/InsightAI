from fastapi import APIRouter

from backend.api.schemas import HealthResponse


router = APIRouter(
    tags=["System"],
)


@router.get(
    "/health",
    response_model=HealthResponse,
)
def health_check() -> HealthResponse:
    """API'nin calisma durumunu kontrol eder."""

    return HealthResponse(
        status="healthy",
        service="InsightAI API",
    )
