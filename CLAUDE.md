# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

BugleBoy is an application that plays bugle calls on a schedule, designed to run on a Raspberry Pi at summer camps. There are two versions:

1. **Web App** (`app/`) - Flask-based web application with admin interface (recommended)
2. **Legacy Apps** (`legacy/`) - Original GUIZero and Small Basic implementations

## Commands

```bash
docker-compose up --build
docker-compose run --rm web sh -c "pip install -r requirements-dev.txt && pytest tests && flake8 --max-line-length 120 app tests"
npm test
```

The app is at `http://localhost:5000` (admin/bugleboy in development).

## Constraints

- **The Pi runs Raspbian Buster: Python 3.7 and Chromium 92.** No walrus operator or `X | Y` types in Python. In `kiosk.css` and `static/js`, nothing newer than Chromium 92: no `:has()`, CSS nesting, `color-mix()`, container queries or `popover`.
- **The Pi's sound output takes one program at a time.** Only the server plays sound on the Pi. The touchscreen page never does.
- **The speakers are on the Pi's headphone jack.** The service starts outside the desktop, so it can't use the desktop's PulseAudio, and the ALSA default is HDMI. `AUDIO_DEVICE` names the jack directly. VLC still reports "playing" when the device is wrong, so the log can't confirm sound came out.
- **A missed bugle is the worst failure.** The scheduler plays a call at any second of its minute, and a sound that fails must not stop it.
- **800x480 touchscreen, no keyboard.** Touch targets are at least 44px and text at least 15px.

## Architecture

- `app/models.py` - schedules on disk, validation, revisions
- `app/settings.py` - schedule in use, theme and custom sounds (`data/settings.json`)
- `app/access.py` - the touchscreen is recognized by a loopback address and a localhost host name. Everything else needs the password
- `app/services/scheduler.py` - checks the time every second and plays calls
- `app/services/sounds.py` - shipped sounds in `sounds/` plus replacements in `data/sounds/`
- `app/services/analysis.py` - ffmpeg: length, waveform, loudness, conversion
- `app/services/audio.py` - VLC playback, or a mock
- `app/static/js/` - shared modules, `kiosk/` for the touchscreen, `advanced/` for the computer editor. Plain ES modules with no build step

`data/` holds everything changed at runtime and is excluded from git and deploys. `schedules/` and `sounds/` only seed a new install. If a shipped recording changes, regenerate its entry in `sounds/analysis.json`, which is keyed by the file's SHA-1.

**Themes:** `themes.js` holds the colors that follow the time of day, and `themes.css` holds the rest. Daylight's CSS values are the defaults in the other stylesheets. A new theme needs an entry in both files and its name in `THEMES` in `app/settings.py`. Everywhere else, use the CSS variables, not fixed colors. In Classic camp, red goes only on white or as a solid fill, because red on green can't be read. A theme change doesn't change `version`, so it never discards someone's undo history.

Both interfaces poll `GET /api/status` and reload `GET /api/library` when its `version` changes. Saving a schedule sends the `revision` it was loaded with, and a mismatch returns 409.

| Endpoint | Purpose |
|----------|---------|
| `POST /api/toggle` | Flip bugles, or set them with `{"enabled": bool}` |
| `PUT /api/theme` | Change the theme on both interfaces, with `{"theme": "classic"}` |
| `POST /api/play/<sound>`, `POST /api/stop` | Play or stop at camp |
| `PUT`, `DELETE /api/schedules/<name>` | Save or delete a schedule |
| `POST /api/schedules/<name>/use` | Put a schedule in use |
| `POST /api/sounds`, `PUT`, `DELETE /api/sounds/<key>` | Add, replace, or remove a custom sound |
| `GET /api/sounds/<key>/audio` | Listen in the browser |
| `POST /api/system/restart`, `/shutdown` | Restart or power off the Pi |

## Deployment

See `ansible/README.md`. The service listens on port 80 as the `pi` user.
