# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a ZMK firmware configuration for a Corne split keyboard with nice!nano v2 controllers and nice!view displays. Firmware is built via GitHub Actions — there is no local build process in this repo.

## Building

Firmware builds automatically on push via GitHub Actions (`.github/workflows/build.yml`), which delegates to the upstream ZMK reusable workflow. To trigger a build manually, push a commit or use the "Run workflow" button on the Actions tab.

The build matrix is defined in `build.yaml`:
- `nice_nano_v2` + `corne_left nice_view_adapter nice_view`
- `nice_nano_v2` + `corne_right nice_view_adapter nice_view`

Downloaded `.uf2` firmware files are flashed by putting the nice!nano into bootloader mode (double-tap reset) and copying the file to the mounted drive.

## Repository Structure

- `config/corne.keymap` — keymap in ZMK's Devicetree syntax (the primary file to edit)
- `config/corne.conf` — Kconfig options (sleep timeout, BT power, display/RGB toggles)
- `config/west.yml` — West manifest pinning ZMK to `main` branch
- `build.yaml` — GitHub Actions build matrix
- `zephyr/module.yml` — marks repo as a Zephyr module with board root at `.`
- `boards/shields/` — placeholder for custom shield definitions (currently empty)

## Keymap Architecture

The keymap (`config/corne.keymap`) uses ZMK's Devicetree format with 4 layers:

| Layer | Index | Activation |
|-------|-------|------------|
| `base_layer` | 0 | always active |
| `nav_layer` | 1 | hold left middle thumb `mo NAV` |
| `sym_layer` | 2 | hold right middle thumb `mo SYM` |
| `fn_layer` | 3 | `conditional_layers` tri-layer when NAV+SYM held |

After editing the keymap, run `python3 cheatsheet.py --pdf` to regenerate `cheatsheet.html` / `cheatsheet.pdf` (needs Chrome).

**Layout format:** Each `bindings` block lists 42 keys in reading order (left half top-to-bottom, right half top-to-bottom). The Corne has 6 columns × 3 rows + 3 thumb keys per side.

**Key binding syntax:**
- `&kp KEY` — key press
- `&mo N` — momentary layer N
- `&mt MOD KEY` — mod-tap (hold=modifier, tap=key)
- `&bt BT_SEL N` / `&bt BT_CLR` / `&bt BT_CLR_ALL` — Bluetooth profile selection/clearing
- `&bootloader` — enter bootloader mode
- `&trans` — transparent (pass through to lower layer)

## Configuration Notes

- Deep sleep is enabled with a 60-minute idle timeout (`CONFIG_ZMK_IDLE_SLEEP_TIMEOUT=3600000` ms)
- Bluetooth TX power is set to +8 dBm for stronger signal
- nice!view display support requires adding `nice_view_adapter nice_view` shields (already in `build.yaml`) — no extra conf needed unless enabling the older OLED (`CONFIG_ZMK_DISPLAY=y`)
- RGB underglow is disabled; enable with `CONFIG_ZMK_RGB_UNDERGLOW=y` and `CONFIG_WS2812_STRIP=y` in `corne.conf`
