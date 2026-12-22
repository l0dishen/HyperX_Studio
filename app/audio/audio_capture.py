
"""Read system-audio packets from the Swift helper."""

import struct
import numpy as np


def read_exact(stream, size):
    """Read exactly the requested number of bytes."""
    data = bytearray(size)
    view = memoryview(data)
    received = 0

    while received < size:
        count = stream.readinto(view[received:])

        if not count:
            raise EOFError("Audio stream ended")

        received += count

    return data


def read_audio_packet(stream):
    """Read one audio packet from Swift."""

    # Header: data size, sample rate, channel count
    header = read_exact(stream, 12)

    data_size, sample_rate, channels = struct.unpack(
        "<III", header
    )

    if data_size == 0 or data_size % 4 != 0:
        raise ValueError("Invalid audio packet size")

    if sample_rate == 0 or channels == 0:
        raise ValueError("Invalid audio format")

    # Audio samples are currently 32-bit floats
    raw_audio = read_exact(stream, data_size)

    samples = np.frombuffer(
        raw_audio,
        dtype="<f4"
    ).copy()

    return samples, sample_rate, channels
