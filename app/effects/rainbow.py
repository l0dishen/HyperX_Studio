"""Diagonal rainbow effect using physical key positions."""

import colorsys
import time
from app.hardware.key_layout import get_key_positions

KEY_POSITIONS = get_key_positions()



def generate_rainbow_frame(mapping, speed=0.15, direction="right"):
    colors = [(0, 0, 0)] * (max(mapping.values()) + 1)
    animation_time = time.monotonic() * speed

    for key_name, led_index in mapping.items():
        if key_name not in KEY_POSITIONS:
            continue

        x, y = KEY_POSITIONS[key_name]

        if direction == "right":
            position = -x
        elif direction == "left":
            position = x
        elif direction == "up":
            position = y
        elif direction == "down":
            position = -y
        else:
            position = -x

        hue = (animation_time + 0.6 * position) % 1.0

        red, green, blue = colorsys.hsv_to_rgb(
            hue, 1.0, 1.0
        )

        colors[led_index] = (
            int(red * 255),
            int(green * 255),
            int(blue * 255)
        )

    return colors
