"""Fonctions sans modèle de la traduction de la parole (Partie B, notebook 02)."""

from __future__ import annotations

import math
import re
import unicodedata

from backend.app.config import (
    E2E_TOK_CAP,
    E2E_TOK_MARGIN,
    E2E_TOK_RATE,
    MT_MAX_OUT,
)


# norm_light, reprise à l'identique du notebook 02 (§6), lui-même repris du notebook 01 (§7.1).
# NLLB (C1) a été entraîné sur des transcriptions normalisées ainsi : la sortie brute de l'ASR
# doit passer par cette fonction avant la traduction.
_DIAC = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭ]")  # diacritiques arabes
_ARDIGITS = str.maketrans(
    "٠١٢٣٤٥٦٧٨٩"
    "۰۱۲۳۴۵۶۷۸۹",
    "01234567890123456789",
)
_PUNCT = re.compile(r"[^\w\s']", re.UNICODE)


def norm_light(text: str) -> str:
    t = unicodedata.normalize("NFKC", str(text)).replace("ـ", "")
    t = _DIAC.sub("", t).translate(_ARDIGITS).lower()
    t = t.replace("’", "'").replace("`", "'").replace("_", " ")
    t = _PUNCT.sub(" ", t)
    t = re.sub(r"(^|\s)'+|'+(\s|$)", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def e2e_token_budget(duration_seconds: float) -> int:
    """Nombre maximal de jetons générés par D1, proportionnel à la durée (notebook 02, §9.1)."""
    return int(min(E2E_TOK_CAP, math.ceil(E2E_TOK_RATE * duration_seconds) + E2E_TOK_MARGIN))


def mt_token_budget(input_tokens: int) -> int:
    """Nombre maximal de jetons générés par NLLB (C1) pour une entrée de cette longueur."""
    return int(min(MT_MAX_OUT, 2 * input_tokens + 16))
