# HyperX RGB Studio

**A macOS menu-bar RGB lighting controller for the HyperX Alloy Origins Core keyboard.**

HyperX RGB Studio provides per-key lighting effects, screen-color synchronization, and system-audio bass reactivity. Lighting settings can be changed live from a compact menu-bar interface.

> **Compatibility:** Developed and tested with the **HyperX Alloy Origins Core** on an **Apple Silicon Mac**. Other HyperX keyboards and Intel Macs have not been verified. This is an independent personal project, not an official HyperX application.

## Features

- **Solid Color** — choose a single color using the macOS color picker.
- **Rainbow** — animated rainbow with adjustable speed and left/right/up/down direction.
- **Screen Sync** — sample screen colors and apply them across the keyboard, with monitor selection, smoothness, and saturation controls.
- **Bass Reactive** — optionally add music-responsive lighting on top of any effect, with Brightness and Vibrant modes and controls for sensitivity, strength, minimum brightness, and saturation boost.
- **Menu-bar controls** — double-click the app's menu-bar icon to show the settings window; use **Quit HyperX RGB Studio** to exit.

While running, the app continuously updates keyboard lighting, overriding the keyboard's built-in lighting animations.

## Install the macOS app (recommended)

1. Open the repository's **[Releases](../../releases)** page.
2. Download the newest `HyperX-RGB-Studio-macOS-arm64.zip` release asset (not GitHub's automatically generated *Source code* ZIP).
3. Double-click the ZIP to extract **HyperX RGB Studio.app**.
4. Drag **HyperX RGB Studio.app** to your **Applications** folder.
5. Open the app. It runs in your **macOS menu bar**; double-click its menu-bar icon to show the controls.
6. Select an effect. The app defaults to **Solid Color**.

### macOS security and permissions

This personal build is **not signed/notarized for public distribution**. macOS Gatekeeper may block the first launch. If macOS offers **Open Anyway**, go to **System Settings → Privacy & Security**, confirm that you trust the downloaded app, and approve it. Do not disable Gatekeeper globally.

**Screen Sync** requires screen-recording permission. **Bass Reactive** may require system-audio recording permission, depending on your macOS version. Approve the relevant prompts and relaunch the app if needed.

> **Apple Silicon:** The published `arm64` build is intended for M-series Macs. A different build may be required for Intel Macs.

## Using the app

| Effect / control | Description |
| --- | --- |
| Solid Color | Select a color using the color picker. |
| Rainbow | Adjust animation speed and direction. |
| Screen Sync | Choose the display to sample; adjust smoothness and saturation. |
| Bass Reactive | Enable an optional audio-reactive overlay on any effect. |
| Brightness mode | Pulse the selected effect's brightness to bass. |
| Vibrant mode | Boost brightness and saturation to bass. |

**To quit:** Open the controls from the menu-bar icon and click **Quit HyperX RGB Studio**. Closing the settings window alone does not necessarily exit the menu-bar application.

## Run from source

You will need macOS, a Python environment with the dependencies listed in `requirements.txt`, Swift tooling, and a connected supported keyboard.

Clone the repository, enter its directory, and create a virtual environment:

```bash
git clone <YOUR_REPOSITORY_URL>
cd HyperXKeyboardRGBController
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The application expects compiled native helpers at:

```text
native/screen_capture
native/audio_capture
```

If these binaries are not included in the repository, compile the Swift sources for your Mac using the project’s build setup before running the GUI. The source files are in `native/`. The native helper executables need to be compatible with your Mac and executable.

Then launch:

```bash
python -m app.ui.menu_bar
```

Keep `key_mapping.json` in the project root; it provides the keyboard's per-key LED mapping.

## Build a `.app` from source

Once the Python dependencies and native Swift helpers are available, install PyInstaller:

```bash
python -m pip install pyinstaller
```

From the project root:

```bash
python -m PyInstaller \
  --noconfirm \
  --clean \
  --onedir \
  --windowed \
  --name "HyperX RGB Studio" \
  --paths . \
  --add-data "key_mapping.json:." \
  --add-binary "native/screen_capture:native" \
  --add-binary "native/audio_capture:native" \
  app/ui/menu_bar.py
```

The resulting bundle will be under `dist/HyperX RGB Studio.app`.

## Troubleshooting

- **No menu-bar icon or keyboard lighting:** Confirm the app is running and the keyboard is connected. If running from source, start it in Terminal to see error messages.
- **Screen Sync doesn't respond:** Check macOS screen-recording permission for the application, then restart it.
- **Bass Reactive doesn't respond:** Check system-audio recording permissions, play audio with audible bass, and try adjusting Bass Sensitivity.
- **A different monitor is selected:** Choose the correct display in Screen Sync. The current display matching works best with monitors of different resolutions.
- **Source launch reports `key_mapping.json` missing:** Restore `key_mapping.json` to the repository root.
- **macOS blocks the downloaded app:** Use Apple's per-app approval flow in **System Settings → Privacy & Security** if you trust the release; don't disable system-wide protections.

## Project layout

```text
app/
  audio/       System-audio capture and bass analysis
  effects/     Rainbow, screen-sync, and audio-reactive effects
  engine/      Central lighting controller and rendering loop
  hardware/    HyperX HID driver and keyboard mapping
  ui/          PySide6 menu-bar app and controls
native/        Swift screen/audio capture helpers and sources
key_mapping.json
requirements.txt
```

## Notes

- This app currently targets the **HyperX Alloy Origins Core**; compatibility with other keyboard models is not guaranteed.
- It is an **unofficial, independent** project and is not affiliated with or endorsed by HyperX.
- The app uses system screen/audio capture only to generate local lighting effects; no cloud service is required by the application's described design.
