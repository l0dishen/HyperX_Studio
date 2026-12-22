
"""Reusable system-audio bass capture."""

import subprocess
from pathlib import Path

from app.audio.audio_capture import read_audio_packet
from app.audio.bass_analyzer import BassAnalyzer


HELPER = Path(__file__).resolve().parents[2] / "native" / "audio_capture"


def stream_bass(sensitivity=20.0, on_process_start=None):
    """Yield bass intensity values from system audio."""

    analyzer = BassAnalyzer(sensitivity=sensitivity)

    process = subprocess.Popen(
        [str(HELPER)],
        stdout=subprocess.PIPE,
        bufsize=0,
    )

    if on_process_start is not None:
        on_process_start(process)

    try:
        while True:
            samples, sample_rate, channels = read_audio_packet(
                process.stdout
            )

            # Refresh sensitivity before analyzing each audio packet
            analyzer.sensitivity = (
                sensitivity() if callable(sensitivity) else sensitivity
            )

            yield analyzer.analyze(samples, sample_rate)


    finally:
        if process.poll() is None:
            process.terminate()

        process.wait()

        if process.stdout:
            process.stdout.close()
