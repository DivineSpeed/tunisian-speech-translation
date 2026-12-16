from __future__ import annotations

import io
import unittest

import numpy as np
import soundfile as sf

from backend.app.services.audio import decode_audio


class DecodeAudioTests(unittest.TestCase):
    def make_wav(self, samples: np.ndarray, sample_rate: int) -> bytes:
        buffer = io.BytesIO()
        sf.write(buffer, samples, sample_rate, format="WAV")
        return buffer.getvalue()

    def test_converts_stereo_audio_to_mono_16khz(self) -> None:
        sample_rate = 22_050
        time_axis = np.arange(sample_rate, dtype=np.float32) / sample_rate
        samples = np.column_stack(
            (
                0.2 * np.sin(2 * np.pi * 440 * time_axis),
                0.1 * np.sin(2 * np.pi * 440 * time_axis),
            )
        )

        audio, duration = decode_audio(self.make_wav(samples, sample_rate), "speech.wav")

        self.assertEqual(audio.shape, (16_000,))
        self.assertAlmostEqual(duration, 1.0, places=3)

    def test_rejects_empty_silent_and_overlong_audio(self) -> None:
        with self.assertRaisesRegex(ValueError, "vide"):
            decode_audio(b"", "empty.wav")

        silence = np.zeros(16_000, dtype=np.float32)
        with self.assertRaisesRegex(ValueError, "silencieux"):
            decode_audio(self.make_wav(silence, 16_000), "silence.wav")

        long_audio = np.zeros(31 * 16_000, dtype=np.float32)
        long_audio[0] = 0.1
        with self.assertRaisesRegex(ValueError, "limite"):
            decode_audio(self.make_wav(long_audio, 16_000), "long.wav")


if __name__ == "__main__":
    unittest.main()
