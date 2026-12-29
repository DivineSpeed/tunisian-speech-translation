from typing import Literal

from pydantic import BaseModel


class ASRResponse(BaseModel):
    text: str
    duration_s: float
    inference_ms: float


TranslationMode = Literal["cascade", "e2e", "both"]


class CascadeTranslation(BaseModel):
    transcription: str
    translation: str
    timings_ms: dict[str, float]   # asr, mt, total


class E2ETranslation(BaseModel):
    translation: str
    timings_ms: dict[str, float]   # total


class TranslateResponse(BaseModel):
    mode: TranslationMode
    target_lang: Literal["en"] = "en"
    duration_s: float
    cascade: CascadeTranslation | None = None
    e2e: E2ETranslation | None = None


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    device: str
    models: dict[str, bool]
