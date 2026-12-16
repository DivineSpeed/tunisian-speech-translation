from __future__ import annotations

from threading import Lock

from backend.app.services.asr_service import TunisianWhisperASR


class ModelRegistry:
    def __init__(self) -> None:
        self._asr: TunisianWhisperASR | None = None
        self._lock = Lock()

    @property
    def is_asr_loaded(self) -> bool:
        return self._asr is not None

    @property
    def device(self) -> str:
        return str(self._asr.device) if self._asr is not None else "not_loaded"

    def get_asr(self) -> TunisianWhisperASR:
        if self._asr is None:
            with self._lock:
                if self._asr is None:
                    self._asr = TunisianWhisperASR()
        return self._asr


model_registry = ModelRegistry()
