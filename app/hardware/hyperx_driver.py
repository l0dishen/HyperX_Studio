"""Direct USB HID communication with the HyperX Alloy Origins Core."""

import hid

LED_COUNT = 94
COLOR_BUFFER_SIZE = 380
PACKET_PAYLOAD_SIZE = 60
PRODUCT_NAME = "HyperX Alloy Origins Core"
RGB_USAGE_PAGE = 0xFF13


def build_color_buffer(colors):
    buffer = bytearray(COLOR_BUFFER_SIZE)
    for led_index, (red, green, blue) in enumerate(colors[:LED_COUNT]):
        segment = (led_index // 12) * 48
        sector = ((led_index // 6) & 1) * 8
        sequence = led_index % 6
        pos = segment + sector + sequence
        buffer[pos] = green
        buffer[pos + 16] = red
        buffer[pos + 32] = blue
    return buffer


def send_rgb_frame(keyboard, colors):
    color_buffer = build_color_buffer(colors)
    for seq, offset in enumerate(range(0, len(color_buffer), PACKET_PAYLOAD_SIZE)):
        chunk = color_buffer[offset:offset + PACKET_PAYLOAD_SIZE]
        packet = bytearray(65)
        packet[1] = 0xA2
        packet[2] = seq
        packet[4] = len(chunk)
        packet[5:5 + len(chunk)] = chunk
        written = keyboard.write(packet)
        if written <= 0:
            raise OSError(f"Failed to send RGB packet {seq}")


def open_keyboard():
    device_info = next((device for device in hid.enumerate()
                        if device.get("product_string") == PRODUCT_NAME
                        and device.get("usage_page") == RGB_USAGE_PAGE), None)
    if device_info is None:
        raise RuntimeError("HyperX Alloy Origins Core RGB interface not found")
    keyboard = hid.device()
    keyboard.open_path(device_info["path"])
    return keyboard
