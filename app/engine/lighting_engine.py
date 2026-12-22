
"""Central controller for HyperX RGB lighting."""

from app.hardware.hyperx_driver import (
    LED_COUNT,
    open_keyboard,
    send_rgb_frame,
)
from app.hardware.key_mapping import load_key_mapping
import threading
import time
from app.effects.rainbow import generate_rainbow_frame
from app.effects.screen_sync import generate_screen_frame, smooth_colors
from app.hardware.screen_worker import ScreenWorker
import subprocess
from pathlib import Path
import re
from app.audio.bass_worker import BassWorker
from app.effects.music import (
    apply_bass_reactivity,
    apply_vibrant_reactivity,
)

SCREEN_WIDTH = 320
SCREEN_HEIGHT = 180

SCREEN_HELPER = (
        Path(__file__).resolve().parents[2]
        / "native"
        / "screen_capture"
)
class LightingEngine:

    def __init__(self):
        self._running = False
        self._thread = None
        self.keyboard = None
        self.mapping = load_key_mapping()

        self.active_effect = "static"
        self.solid_color = (180, 0, 255)
        self.rainbow_speed = 1.0
        self.rainbow_direction = "right"

        # Screen Sync settings
        self.screen_smoothness = 0.7
        self.screen_saturation = 0.5

        # Screen capture state
        self.screen_helper = None
        self.screen_worker = None
        self.previous_screen_colors = None
        self.screen_display_id = None

        # Bass Reactive settings
        self.bass_reactive_enabled = False
        self.bass_reactive_mode = "vibrant"

        self.bass_sensitivity = 20.0
        self.bass_strength = 0.8
        self.bass_minimum_brightness = 0.3
        self.bass_saturation_boost = 0.7

        # Background audio capture
        self.bass_worker = BassWorker(
            sensitivity=self.bass_sensitivity
        )




    def start(self):
            """Open the keyboard and start continuous RGB rendering."""
            if self._thread is not None and self._thread.is_alive():
                return

            if self.keyboard is None:
                self.keyboard = open_keyboard()

            self._running = True
            self._thread = threading.Thread(
                target=self._render_loop,
                daemon=True,
            )
            self._thread.start()



    def set_solid_color(self, rgb):
        """Update the selected solid color."""
        self.solid_color = tuple(rgb)
        self.active_effect = "static"



    def set_effect(self, effect):
        """Change the active lighting effect."""
        if effect in ("static", "rainbow", "screen_sync"):
            self.active_effect = effect



    def set_bass_reactive(self, enabled):
        """Enable or disable Bass Reactive audio capture."""

        enabled = bool(enabled)

        if enabled == self.bass_reactive_enabled:
            return

        self.bass_reactive_enabled = enabled

        if enabled:
            self.bass_worker.sensitivity = self.bass_sensitivity
            self.bass_worker.start()
        else:
            self.bass_worker.stop()



    def list_capture_displays(self):
        """Get available ScreenCaptureKit display IDs."""

        output = subprocess.check_output(
            [str(SCREEN_HELPER), "--list"],
            text=True,
        )

        displays = []

        for line in output.splitlines():
            match = re.match(r"(\d+):.*\(ID (\d+)\)", line)

            if match:
                displays.append({
                    "number": int(match.group(1)),
                    "id": match.group(2),
                    "description": line,
                })

        return displays



    def start_screen_capture(self, display_id):
        """Start capturing the selected monitor."""

        if self.screen_helper is not None:
            return

        if not SCREEN_HELPER.is_file():
            raise FileNotFoundError(
                "Screen capture helper not found. "
                "Compile native/screen_capture first."
            )

        self.screen_display_id = str(display_id)

        self.screen_helper = subprocess.Popen(
            [
                str(SCREEN_HELPER),
                "--display-id",
                self.screen_display_id,
            ],
            stdout=subprocess.PIPE,
            stderr=None,
            bufsize=0,
        )

        self.screen_worker = ScreenWorker(
            self.screen_helper.stdout,
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
        )

        self.screen_worker.start()


    def stop_screen_capture(self):
        """Stop the Swift screen capture process safely."""

        if self.screen_helper is not None:
            self.screen_helper.terminate()

            try:
                self.screen_helper.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.screen_helper.kill()
                self.screen_helper.wait()

            if self.screen_helper.stdout is not None:
                self.screen_helper.stdout.close()

        if self.screen_worker is not None:
            self.screen_worker.stop()

        self.screen_helper = None
        self.screen_worker = None
        self.screen_display_id = None
        self.previous_screen_colors = None


    def _render_loop(self):
        """Continuously update the keyboard lighting."""
        while self._running:
            frame_start = time.monotonic()
            if self.active_effect == "static":
                colors = [(0, 0, 0)] * LED_COUNT

                for led_index in self.mapping.values():
                    colors[led_index] = self.solid_color

            elif self.active_effect == "rainbow":
                colors = generate_rainbow_frame(
                    self.mapping,
                    speed=self.rainbow_speed,
                    direction=self.rainbow_direction,
                )


            elif self.active_effect == "screen_sync":
                screenshot = (
                    self.screen_worker.get_frame()
                    if self.screen_worker is not None
                    else None
                )

                if screenshot is not None:
                    detected = generate_screen_frame(
                        self.mapping,
                        screenshot,
                        saturation=self.screen_saturation,
                    )

                    colors = smooth_colors(
                        detected,
                        self.previous_screen_colors,
                        smoothness=self.screen_smoothness,
                    )

                    self.previous_screen_colors = colors
                else:
                    colors = (
                        self.previous_screen_colors
                        if self.previous_screen_colors is not None
                        else [(0, 0, 0)] * LED_COUNT
                    )


            else:
                colors = [(0, 0, 0)] * LED_COUNT

            # Apply Bass Reactive to the current lighting effect
            if self.bass_reactive_enabled:
                bass_level = self.bass_worker.get_level()

                if self.bass_reactive_mode == "vibrant":
                    colors = apply_vibrant_reactivity(
                        colors,
                        bass_level,
                        strength=self.bass_strength,
                        minimum_brightness=self.bass_minimum_brightness,
                        saturation_boost=self.bass_saturation_boost,
                    )

                elif self.bass_reactive_mode == "brightness":
                    colors = apply_bass_reactivity(
                        colors,
                        bass_level,
                        strength=self.bass_strength,
                        minimum_brightness=self.bass_minimum_brightness,
                    )

            if self.keyboard is not None:
                send_rgb_frame(self.keyboard, colors)


            # Maintain approximately 30 FPS
            elapsed = time.monotonic() - frame_start
            time.sleep(max(0, 1 / 30 - elapsed))



    def stop(self):
        """Stop rendering before closing the keyboard."""
        self._running = False
        self.stop_screen_capture()
        self.bass_worker.stop()

        if self._thread is not None:
            self._thread.join()
            self._thread = None

        if self.keyboard is not None:
            self.keyboard.close()
            self.keyboard = None


