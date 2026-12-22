
"""Detect bass energy from system audio using FFT."""

import numpy as np


class BassAnalyzer:
    def __init__(
            self,
            bass_min=40,
            bass_max=180,
            sensitivity=8.0,
            fft_size=4096,
    ):
        self.bass_min = bass_min
        self.bass_max = bass_max
        self.sensitivity = sensitivity
        self.fft_size = fft_size
        self.buffer = np.zeros(fft_size, dtype=np.float32)
        self.filled = 0

    def analyze(self, samples, sample_rate):
        samples = np.asarray(samples, dtype=np.float32)

        # Maintain recent audio history for better bass resolution.
        count = min(len(samples), self.fft_size)
        self.buffer = np.roll(self.buffer, -count)
        self.buffer[-count:] = samples[-count:]
        self.filled = min(self.fft_size, self.filled + count)

        if self.filled < self.fft_size:
            return 0.0

        window = np.hanning(self.fft_size)
        spectrum = np.abs(np.fft.rfft(self.buffer * window))
        frequencies = np.fft.rfftfreq(
            self.fft_size,
            d=1.0 / sample_rate,
        )

        bass_mask = (
                (frequencies >= self.bass_min)
                & (frequencies <= self.bass_max)
        )

        if not np.any(bass_mask):
            return 0.0

        bass_energy = np.sqrt(
            np.mean(spectrum[bass_mask] ** 2)
        ) / (self.fft_size / 2)

        return float(np.clip(
            bass_energy * self.sensitivity,
            0.0,
            1.0,
            ))
