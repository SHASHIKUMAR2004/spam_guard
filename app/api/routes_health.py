from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse
from app.services.inference import inference_service

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="ok",
        model_loaded=inference_service.is_loaded,
        app_name=settings.APP_NAME,
    )