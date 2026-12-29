from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = Path(
    os.environ.get("KELMA_MODEL_DIR", PROJECT_ROOT / "models" / "best")
).resolve()
CHECKPOINT_PATH = MODEL_DIR / "model.safetensors"

# Partie B : traduction de la parole vers l'anglais (systèmes D1 et C1 du notebook 02)
E2E_MODEL_DIR = Path(
    os.environ.get("KELMA_E2E_DIR", PROJECT_ROOT / "models" / "D1")
).resolve()
MT_MODEL_DIR = Path(
    os.environ.get("KELMA_MT_DIR", PROJECT_ROOT / "models" / "C1")
).resolve()

# Paramètres de décodage identiques à ceux des systèmes évalués dans le notebook 02
CASCADE_ASR_BEAMS = 5              # transcriptions de la Partie A utilisées par C1 : beam 5
CASCADE_ASR_MAX_NEW_TOKENS = 200   # borne de la Partie A (MAX_NEW_TOKENS)
E2E_BEAMS = 5
E2E_TOK_RATE = 7.042253521126392   # TOK_RATE_P99 du notebook 02 (§9.1), jetons / s d'audio
E2E_TOK_MARGIN = 10
E2E_TOK_CAP = 440
MT_SRC_LANG = "aeb_Arab"
MT_TGT_LANG = "eng_Latn"
MT_BEAMS = 4
MT_MAX_IN = 256
MT_MAX_OUT = 256
SAMPLE_RATE = 16_000
MAX_DURATION_SECONDS = 30
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
API_PREFIX = "/api"
