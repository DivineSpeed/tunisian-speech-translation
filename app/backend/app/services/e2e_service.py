"""Traduction directe (end-to-end) : audio tunisien -> anglais avec D1 (notebook 02, §9)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor

from backend.app.config import E2E_BEAMS, E2E_MODEL_DIR, SAMPLE_RATE
from backend.app.services.st_text import e2e_token_budget


@dataclass(frozen=True)
class DirectTranslationResult:
    translation: str
    inference_seconds: float


class DirectWhisperTranslator:
    """whisper-small fine-tuné pour la traduction (D1), décodé comme dans le notebook 02."""

    def __init__(self, model_dir: Path = E2E_MODEL_DIR) -> None:
        if not model_dir.is_dir():
            raise FileNotFoundError(f"Dossier du modèle D1 introuvable : {model_dir}")
        if not (model_dir / "model.safetensors").is_file():
            raise FileNotFoundError(f"Poids du modèle D1 introuvables : {model_dir / 'model.safetensors'}")

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.float16 if self.device.type == "cuda" else torch.float32
        self.processor = WhisperProcessor.from_pretrained(model_dir, local_files_only=True)
        self.model = WhisperForConditionalGeneration.from_pretrained(
            model_dir,
            dtype=dtype,
            local_files_only=True,
        )
        self.model.to(self.device)
        self.model.eval()

    def translate(self, audio: np.ndarray, duration_seconds: float) -> DirectTranslationResult:
        features = self.processor.feature_extractor(
            audio,
            sampling_rate=SAMPLE_RATE,
            return_tensors="pt",
        ).input_features.to(self.device, dtype=self.model.dtype)

        started_at = time.perf_counter()
        with torch.inference_mode():
            generated_ids = self.model.generate(
                input_features=features,
                language="ar",
                task="translate",
                num_beams=E2E_BEAMS,
                max_new_tokens=e2e_token_budget(duration_seconds),
            )
        inference_seconds = time.perf_counter() - started_at
        translation = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

        return DirectTranslationResult(translation=translation, inference_seconds=inference_seconds)
