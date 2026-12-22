"""Per-key screen sampling and adjustable saturation/smoothing."""

import colorsys
import numpy as np
from app.hardware.key_layout import get_key_positions

KEY_POSITIONS = get_key_positions()


def boost_saturation(rgb, strength=1.4):
    r, g, b = (channel / 255 for channel in rgb)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    s = min(1.0, max(0.0, s * strength))
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return round(r * 255), round(g * 255), round(b * 255)


def smooth_colors(current_colors, previous_colors, smoothness=0.7):
    smoothness = max(0.0, min(0.95, smoothness))
    if previous_colors is None:
        return current_colors.copy()
    if len(current_colors) != len(previous_colors):
        raise ValueError("RGB frame sizes do not match")
    return [
        tuple(round(previous[i] * smoothness + current[i] * (1.0 - smoothness))
              for i in range(3))
        for current, previous in zip(current_colors, previous_colors)
    ]


def generate_screen_frame(mapping, screenshot, saturation=1.4):
    """Accept a BGRA numpy image captured by the Swift streaming helper."""
    height, width = screenshot.shape[:2]
    colors = [(0, 0, 0)] * (max(mapping.values()) + 1)
    radius = max(5, min(width, height) // 30)

    for key_name, led_index in mapping.items():
        position = KEY_POSITIONS.get(key_name)
        if position is None:
            continue
        x, y = position
        pixel_x = min(max(int(x * (width - 1)), 0), width - 1)
        pixel_y = min(max(int(y * (height - 1)), 0), height - 1)
        region = screenshot[
            max(0, pixel_y - radius):min(height, pixel_y + radius + 1),
            max(0, pixel_x - radius):min(width, pixel_x + radius + 1), :3
        ]
        blue, green, red = region.mean(axis=(0, 1))
        colors[led_index] = boost_saturation(
            (int(red), int(green), int(blue)), strength=saturation
        )
    return colors
