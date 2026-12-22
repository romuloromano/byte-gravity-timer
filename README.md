# Byte Gravity Timer

[🇺🇸 English](README.md) | [🇧🇷 Português](README.pt-BR.md)

A minimalist 3D desktop gravity cube timer built for focus without adding another browser tab or bloated window to your screen.

This repository intentionally documents the project's evolution **from MVP to native product**:

- **`v1-mvp-web/`** — Web prototype (HTML/CSS 3D + `pywebview`) used to validate the physics, fluid color transition, and countdown/count-up modes.
- **`v2-cube-clean/`** — First standalone native Python + PySide6 proof of concept (single file) with true desktop transparency and adjustable opacity.
- **`v3-modular/`** — Clean modular architecture (`main.py`, `themes.py`, `cube_math.py`, `timer_core.py`, `sound.py`, `widget.py`) featuring:
  - **Option A ultra-clean face:** no external digital pill — the active face swaps directly from `30 MIN` to `29:59` when running.
  - **5 configurable themes:** Byte (default), Office, Retro (Windows 1.0 CRT green-on-black), Pixel (8-bit), and Gamer (neon).
  - **Per-theme synthesized audio:** lightweight in-memory WAV sound engine (`winsound`, zero extra dependencies) with a mute toggle.
  - **Full right-click control:** Start/Pause, Reset, Time selection (`5`–`60 min`), Countdown/Count-up, Auto-start on rotate, Themes, Sound toggle, and Opacity.

## Quick Start (`v3-modular`)

```bash
pip install PySide6
cd v3-modular
python main.py
```

## Controls

- **Left-click + drag:** move the cube anywhere on screen
- **Mouse wheel** or **`Shift` + drag** (or middle-click drag): rotate faces with inertia and magnetic snap
- **Double-click:** Start / Pause
- **Right-click:** open context menu (Time, Mode, Theme, Sound, Opacity, Quit)

## Build Windows Executable

```bash
cd v3-modular
pip install pyinstaller pillow
python make_icon.py
pyinstaller --noconsole --onefile --icon=cube.ico --name="Byte Gravity Timer" main.py
```

The standalone `.exe` will be created in `v3-modular/dist/Byte Gravity Timer.exe`.