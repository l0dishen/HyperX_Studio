"""Optional diagnostic: map LED indexes. Does not run during normal app use."""

import json
from pathlib import Path

from app.hardware.hyperx_driver import LED_COUNT, open_keyboard, send_rgb_frame

MAPPING_FILE = Path(__file__).resolve().parents[2] / "key_mapping.json"


def main():
    existing = json.loads(MAPPING_FILE.read_text(encoding="utf-8")) if MAPPING_FILE.exists() else {}
    keyboard = open_keyboard()
    try:
        for led_index in range(LED_COUNT):
            colors = [(0, 0, 0)] * LED_COUNT
            colors[led_index] = (255, 0, 0)
            send_rgb_frame(keyboard, colors)
            answer = input(f"LED {led_index} (currently {existing.get(str(led_index), 'unmapped')}): ").strip()
            if answer:
                existing[str(led_index)] = answer.upper()
                MAPPING_FILE.write_text(json.dumps(existing, indent=4) + "\n", encoding="utf-8")
    finally:
        keyboard.close()


if __name__ == "__main__":
    main()
