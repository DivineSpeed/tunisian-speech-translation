from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_model
from tokenizers import Tokenizer
from transformers import (
    GenerationConfig,
    WhisperConfig,
    WhisperFeatureExtractor,
    WhisperForConditionalGeneration,
    WhisperProcessor,
    WhisperTokenizerFast,
)

from backend.app.config import CHECKPOINT_PATH, MODEL_DIR, SAMPLE_RATE


@dataclass(frozen=True)
class TranscriptionResult:
    text: str
    duration_seconds: float
    inference_seconds: float


class TunisianWhisperASR:
    def __init__(
        self,
        model_dir: Path = MODEL_DIR,
        checkpoint_path: Path = CHECKPOINT_PATH,
    ) -> None:
        if not model_dir.is_dir():
            raise FileNotFoundError(f"Dossier du modèle introuvable : {model_dir}")
        if not checkpoint_path.is_file():
            raise FileNotFoundError(f"Checkpoint introuvable : {checkpoint_path}")

        tokenizer_path = model_dir / "tokenizer.json"
        if not tokenizer_path.is_file():
            raise FileNotFoundError(f"Tokenizer introuvable : {tokenizer_path}")

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        tokenizer_backend = Tokenizer.from_file(str(tokenizer_path))
        tokenizer = WhisperTokenizerFast(
            tokenizer_object=tokenizer_backend,
            language="arabic",
            task="transcribe",
        )
        self.processor = WhisperProcessor(WhisperFeatureExtractor(), tokenizer)
        config = WhisperConfig.from_pretrained(model_dir, local_files_only=True)
        self.model = WhisperForConditionalGeneration(config)
        self.model.generation_config = GenerationConfig.from_pretrained(
            model_dir,
            local_files_only=True,
        )
        load_model(self.model, str(checkpoint_path), strict=True, device="cpu")
        self.model.to(self.device)
        self.model.eval()

    def transcribe(
        self,
        audio: np.ndarray,
        duration_seconds: float,
        num_beams: int = 1,
        max_new_tokens: int = 225,
    ) -> TranscriptionResult:
        inputs = self.processor(
            audio,
            sampling_rate=SAMPLE_RATE,
            return_tensors="pt",
            return_attention_mask=True,
        )
        input_features = inputs.input_features.to(self.device)
        attention_mask = inputs.attention_mask.to(self.device)

        started_at = time.perf_counter()
        with torch.inference_mode():
            generated_ids = self.model.generate(
                input_features,
                attention_mask=attention_mask,
                language="arabic",
                task="transcribe",
                num_beams=num_beams,
                max_new_tokens=max_new_tokens,
            )
        inference_seconds = time.perf_counter() - started_at
        text = self.processor.batch_decode(
            generated_ids,
            skip_special_tokens=True,
        )[0].strip()

        return TranscriptionResult(
            text=text,
            duration_seconds=duration_seconds,
            inference_seconds=inference_seconds,
        )
