from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.app.config import MAX_UPLOAD_BYTES
from backend.app.schemas import (
    CascadeTranslation,
    E2ETranslation,
    TranslateResponse,
    TranslationMode,
)
from backend.app.services.audio import decode_audio
from backend.app.services.pipeline import run_cascade, run_direct


router = APIRouter()


@router.post("/translate", response_model=TranslateResponse)
def translate_audio(
    file: UploadFile = File(...),
    mode: TranslationMode = Form("both"),
) -> TranslateResponse:
    audio_bytes = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(audio_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Le fichier dépasse la limite de {MAX_UPLOAD_BYTES // (1024 * 1024)} Mo.",
        )

    try:
        audio, duration_seconds = decode_audio(audio_bytes, file.filename or "audio")
        response = TranslateResponse(mode=mode, duration_s=duration_seconds)

        if mode in ("cascade", "both"):
            cascade = run_cascade(audio, duration_seconds)
            response.cascade = CascadeTranslation(
                transcription=cascade.transcription,
                translation=cascade.translation,
                timings_ms={
                    "asr": cascade.asr_seconds * 1000,
                    "mt": cascade.mt_seconds * 1000,
                    "total": (cascade.asr_seconds + cascade.mt_seconds) * 1000,
                },
            )

        if mode in ("e2e", "both"):
            direct = run_direct(audio, duration_seconds)
            response.e2e = E2ETranslation(
                translation=direct.translation,
                timings_ms={"total": direct.inference_seconds * 1000},
            )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return response
