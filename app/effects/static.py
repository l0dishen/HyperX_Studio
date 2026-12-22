from app.hardware.key_mapping import set_key_color


def generate_static_frame(mapping):
    # Create a blank frame using the mapping's LED range
    led_count = max(mapping.values()) + 1
    colors = [(0, 0, 0)] * led_count

    # Set individual key colors
    set_key_color(colors, "ESC", (255, 0, 0), mapping)
    set_key_color(colors, "ENTER", (0, 0, 255), mapping)
    set_key_color(colors, "SPACE", (150, 0, 255), mapping)

    return colors
