
"""Background bass detection for RGB effects."""

import threading

from app.audio.bass_capture import stream_bass


class BassWorker:
    def __init__(self, sensitivity=20.0):
        self.sensitivity = sensitivity
        self.bass_level = 0.0
        self._stop_event = threading.Event()
        self._thread = None
        self._process = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            daemon=True,
        )
        self._thread.start()

    def _run(self):
        try:
            for level in stream_bass(
                    lambda: self.sensitivity,
                    on_process_start=self._on_process_start
            ):
                if self._stop_event.is_set():
                    break

                self.bass_level = level

        except EOFError:
            pass
        except Exception as error:
            print(f"Bass capture error: {error}")

    def get_level(self):
        return self.bass_level

    def _on_process_start(self, process):
        self._process = process

        # Handle a stop request that arrived during startup.
        if self._stop_event.is_set():
            process.terminate()

    def stop(self):
        self._stop_event.set()

        # Stop Swift first to unblock the audio-reading thread.
        if self._process is not None:
            if self._process.poll() is None:
                self._process.terminate()

        if self._thread:
            self._thread.join(timeout=2)

        self.bass_level = 0.0
