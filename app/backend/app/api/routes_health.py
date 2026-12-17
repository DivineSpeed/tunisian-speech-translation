from fastapi import APIRouter

from backend.app.models.registry import model_registry
from backend.app.schemas import HealthResponse


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        model_loaded=model_registry.is_asr_loaded,
        device=model_registry.device,
        models=model_registry.loaded_models,
    )
