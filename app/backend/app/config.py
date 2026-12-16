from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = Path(
    os.environ.get("KELMA_MODEL_DIR", PROJECT_ROOT / "models" / "best")
).resolve()
CHECKPOINT_PATH = MODEL_DIR / "model.safetensors"
SAMPLE_RATE = 16_000
MAX_DURATION_SECONDS = 30
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
API_PREFIX = "/api"
