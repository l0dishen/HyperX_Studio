
"""Background reader for Swift ScreenCaptureKit frames."""

import threading
import numpy as np


class ScreenWorker:
    def __init__(self, stream, width, height):
        self.stream = stream
        self.width = width
        self.height = height
        self.frame_bytes = width * height * 4

        self.latest_frame = None
        self._lock = threading.Lock()
        self._thread = None
        self._running = False

    def start(self):
        self._running = True
        self._thread = threading.Thread(
            target=self._read_loop,
            daemon=True,
        )
        self._thread.start()

    def _read_loop(self):
        while self._running:
            data = bytearray(self.frame_bytes)
            view = memoryview(data)
            received = 0

            while received < self.frame_bytes:
                count = self.stream.readinto(view[received:])

                if not count:
                    self._running = False
                    return

                received += count

            frame = np.frombuffer(
                data, dtype=np.uint8
            ).reshape(self.height, self.width, 4)

            with self._lock:
                self.latest_frame = frame

    def get_frame(self):
        with self._lock:
            return self.latest_frame

    def stop(self):
        self._running = False
