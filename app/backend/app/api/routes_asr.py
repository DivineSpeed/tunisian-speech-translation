from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app.config import MAX_UPLOAD_BYTES
from backend.app.models.registry import model_registry
from backend.app.schemas import ASRResponse
from backend.app.services.audio import decode_audio


router = APIRouter()


@router.post("/asr", response_model=ASRResponse)
def transcribe_audio(file: UploadFile = File(...)) -> ASRResponse:
    audio_bytes = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(audio_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Le fichier dépasse la limite de {MAX_UPLOAD_BYTES // (1024 * 1024)} Mo.",
        )

    try:
        audio, duration_seconds = decode_audio(audio_bytes, file.filename or "audio")
        result = model_registry.get_asr().transcribe(audio, duration_seconds)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return ASRResponse(
        text=result.text,
        duration_s=result.duration_seconds,
        inference_ms=result.inference_seconds * 1000,
    )
