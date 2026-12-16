from pydantic import BaseModel


class ASRResponse(BaseModel):
    text: str
    duration_s: float
    inference_ms: float


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    device: str
