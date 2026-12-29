"""Traduction texte -> texte de la cascade : transcription tunisienne -> anglais avec C1 (notebook 02, §10)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from backend.app.config import MT_BEAMS, MT_MAX_IN, MT_MODEL_DIR, MT_SRC_LANG, MT_TGT_LANG
from backend.app.services.st_text import mt_token_budget, norm_light


@dataclass(frozen=True)
class TextTranslationResult:
    source: str            # texte réellement traduit (transcription après norm_light)
    translation: str
    inference_seconds: float


class NLLBTranslator:
    """NLLB-200-distilled-600M fine-tuné (C1), décodé comme dans le notebook 02."""

    def __init__(self, model_dir: Path = MT_MODEL_DIR) -> None:
        if not model_dir.is_dir():
            raise FileNotFoundError(f"Dossier du modèle C1 introuvable : {model_dir}")
        if not (model_dir / "model.safetensors").is_file():
            raise FileNotFoundError(f"Poids du modèle C1 introuvables : {model_dir / 'model.safetensors'}")

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.float16 if self.device.type == "cuda" else torch.float32
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_dir,
            src_lang=MT_SRC_LANG,
            local_files_only=True,
        )
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            model_dir,
            dtype=dtype,
            local_files_only=True,
        )
        self.model.to(self.device)
        self.model.eval()
        self.target_token_id = self.tokenizer.convert_tokens_to_ids(MT_TGT_LANG)

    def translate(self, text: str) -> TextTranslationResult:
        source = norm_light(text)
        if not source:
            return TextTranslationResult(source="", translation="", inference_seconds=0.0)

        encoded = self.tokenizer(
            [source],
            return_tensors="pt",
            truncation=True,
            max_length=MT_MAX_IN,
        ).to(self.device)

        started_at = time.perf_counter()
        with torch.inference_mode():
            generated_ids = self.model.generate(
                **encoded,
                num_beams=MT_BEAMS,
                max_new_tokens=mt_token_budget(encoded.input_ids.shape[1]),
                forced_bos_token_id=self.target_token_id,
            )
        inference_seconds = time.perf_counter() - started_at
        translation = self.tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()

        return TextTranslationResult(
            source=source,
            translation=translation,
            inference_seconds=inference_seconds,
        )
