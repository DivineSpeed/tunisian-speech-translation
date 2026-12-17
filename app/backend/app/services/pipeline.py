"""Orchestration de la traduction de la parole : cascade (C1) et directe (D1)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from backend.app.config import CASCADE_ASR_BEAMS, CASCADE_ASR_MAX_NEW_TOKENS
from backend.app.models.registry import model_registry
from backend.app.services.e2e_service import DirectTranslationResult


@dataclass(frozen=True)
class CascadeResult:
    transcription: str      # sortie brute de l'ASR (affichée)
    mt_input: str           # transcription après norm_light (texte réellement traduit)
    translation: str
    asr_seconds: float
    mt_seconds: float


def run_cascade(audio: np.ndarray, duration_seconds: float) -> CascadeResult:
    """ASR de la Partie A (beam 5, comme les transcriptions utilisées par C1) puis NLLB fine-tuné."""
    asr = model_registry.get_asr().transcribe(
        audio,
        duration_seconds,
        num_beams=CASCADE_ASR_BEAMS,
        max_new_tokens=CASCADE_ASR_MAX_NEW_TOKENS,
    )
    mt = model_registry.get_mt().translate(asr.text)
    return CascadeResult(
        transcription=asr.text,
        mt_input=mt.source,
        translation=mt.translation,
        asr_seconds=asr.inference_seconds,
        mt_seconds=mt.inference_seconds,
    )


def run_direct(audio: np.ndarray, duration_seconds: float) -> DirectTranslationResult:
    """Un seul modèle, de l'audio à l'anglais, sans transcription intermédiaire (D1)."""
    return model_registry.get_e2e().translate(audio, duration_seconds)
