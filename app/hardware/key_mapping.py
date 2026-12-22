
import json
from pathlib import Path

MAPPING_FILE = (
        Path(__file__).resolve().parents[2]
        / "key_mapping.json"
)


def load_key_mapping():
    with MAPPING_FILE.open("r", encoding="utf-8") as file:
        mapping = json.load(file)

    return {
        key_name: int(led_index)
        for led_index, key_name in mapping.items()
    }


def set_key_color(colors, key_name, rgb, mapping):
    key_name = key_name.upper()

    if key_name not in mapping:
        raise ValueError(f"Unknown key: {key_name}")

    led_index = mapping[key_name]
    colors[led_index] = rgb


if __name__ == "__main__":
    mapping = load_key_mapping()

    print("Loaded", len(mapping), "keys")
    print("ESC LED index:", mapping.get("ESC"))
    print("ENTER LED index:", mapping.get("ENTER"))
    print("F12 LED index:", mapping.get("F12"))
