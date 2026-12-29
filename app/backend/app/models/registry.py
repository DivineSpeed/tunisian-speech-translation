from __future__ import annotations

from threading import Lock

from backend.app.services.asr_service import TunisianWhisperASR
from backend.app.services.e2e_service import DirectWhisperTranslator
from backend.app.services.mt_service import NLLBTranslator


class ModelRegistry:
    def __init__(self) -> None:
        self._asr: TunisianWhisperASR | None = None
        self._e2e: DirectWhisperTranslator | None = None
        self._mt: NLLBTranslator | None = None
        self._lock = Lock()

    @property
    def is_asr_loaded(self) -> bool:
        return self._asr is not None

    @property
    def loaded_models(self) -> dict[str, bool]:
        return {"asr": self._asr is not None, "e2e": self._e2e is not None, "mt": self._mt is not None}

    @property
    def device(self) -> str:
        for model in (self._asr, self._e2e, self._mt):
            if model is not None:
                return str(model.device)
        return "not_loaded"

    def get_asr(self) -> TunisianWhisperASR:
        if self._asr is None:
            with self._lock:
                if self._asr is None:
                    self._asr = TunisianWhisperASR()
        return self._asr

    def get_e2e(self) -> DirectWhisperTranslator:
        if self._e2e is None:
            with self._lock:
                if self._e2e is None:
                    self._e2e = DirectWhisperTranslator()
        return self._e2e

    def get_mt(self) -> NLLBTranslator:
        if self._mt is None:
            with self._lock:
                if self._mt is None:
                    self._mt = NLLBTranslator()
        return self._mt


model_registry = ModelRegistry()
