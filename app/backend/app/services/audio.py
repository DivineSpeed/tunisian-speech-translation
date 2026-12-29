from __future__ import annotations

import io
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from backend.app.config import MAX_DURATION_SECONDS, SAMPLE_RATE


def decode_audio(audio_bytes: bytes, filename: str) -> tuple[np.ndarray, float]:
    if not audio_bytes:
        raise ValueError("Le fichier audio est vide.")

    extension = Path(filename).suffix.lower().lstrip(".")
    try:
        samples, sample_rate = sf.read(
            io.BytesIO(audio_bytes),
            dtype="float32",
            always_2d=True,
        )
    except (RuntimeError, ValueError):
        try:
            from pydub import AudioSegment

            decoded = AudioSegment.from_file(
                io.BytesIO(audio_bytes),
                format=extension or None,
            )
            decoded = decoded.set_channels(1).set_frame_rate(SAMPLE_RATE).set_sample_width(2)
            samples = np.asarray(decoded.get_array_of_samples(), dtype=np.float32) / 32768.0
            sample_rate = SAMPLE_RATE
        except Exception as exc:
            raise ValueError(
                "Impossible de lire cet audio. Pour les formats MP3/M4A, installez FFmpeg "
                "et ajoutez-le au PATH."
            ) from exc

    if samples.size == 0:
        raise ValueError("Aucun échantillon audio n'a été détecté.")

    samples = np.asarray(samples, dtype=np.float32)
    if samples.ndim == 2:
        samples = samples.mean(axis=1)
    if not math.isfinite(float(sample_rate)) or sample_rate <= 0:
        raise ValueError("La fréquence d'échantillonnage de l'audio est invalide.")

    duration_seconds = len(samples) / sample_rate
    if duration_seconds > MAX_DURATION_SECONDS:
        raise ValueError(
            f"L'audio dure {duration_seconds:.1f} s. La limite actuelle est "
            f"{MAX_DURATION_SECONDS} s."
        )
    if duration_seconds < 0.1:
        raise ValueError("L'audio est trop court pour être transcrit.")

    if sample_rate != SAMPLE_RATE:
        divisor = math.gcd(int(sample_rate), SAMPLE_RATE)
        samples = resample_poly(
            samples,
            SAMPLE_RATE // divisor,
            int(sample_rate) // divisor,
        ).astype(np.float32)

    peak = float(np.max(np.abs(samples)))
    if peak < 1e-5:
        raise ValueError("L'audio semble silencieux. Vérifiez le microphone ou le fichier.")
    if peak > 1.0:
        samples = samples / peak

    return samples, duration_seconds
