
"""Audio-reactive modifiers for existing RGB effects."""


def apply_bass_reactivity(
        colors,
        bass_level,
        strength=0.7,
        minimum_brightness=0.3,
):
    """Pulse an existing RGB frame without changing its colors."""

    bass_level = max(0.0, min(1.0, bass_level))
    strength = max(0.0, min(1.0, strength))
    minimum_brightness = max(0.0, min(1.0, minimum_brightness))

    pulse = minimum_brightness + (
            1.0 - minimum_brightness
    ) * bass_level

    multiplier = (1.0 - strength) + strength * pulse


    return [
        tuple(
            max(0, min(255, round(channel * multiplier)))
            for channel in rgb
        )
        for rgb in colors
    ]


def apply_vibrant_reactivity(
        colors,
        bass_level,
        strength=0.8,
        minimum_brightness=0.25,
        saturation_boost=0.5,
):
    """Boost brightness and saturation while preserving base hues."""

    import colorsys

    bass_level = max(0.0, min(1.0, bass_level))
    strength = max(0.0, min(1.0, strength))

    result = []

    for red, green, blue in colors:
        h, s, v = colorsys.rgb_to_hsv(
            red / 255,
            green / 255,
            blue / 255,
            )

        # Increase color saturation with bass
        s = min(1.0, s + bass_level * saturation_boost)

        # Boost brightness toward maximum on bass hits
        boost = bass_level * strength
        v = min(1.0, v + (1.0 - v) * boost)

        # Keep a minimum brightness for visible colors
        if v > 0:
            v = max(v, minimum_brightness)

        r, g, b = colorsys.hsv_to_rgb(h, s, v)

        result.append((
            round(r * 255),
            round(g * 255),
            round(b * 255),
        ))

    return result
