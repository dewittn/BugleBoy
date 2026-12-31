# BugleBoy

By Nelson de Witt

BugleBoy plays bugle calls on a schedule, designed for [Camp Frank A. Day](https://www.wsymca.org/camps/frank-a-day). It runs on a Raspberry Pi with a touchscreen in kiosk mode.

## Versions

- **Web Application** (`app/`) - Touchscreen interface plus an editor for a full computer (recommended)
- **Legacy Apps** (`legacy/`) - Original GUIZero and Small Basic implementations

## Quick Start (Docker)

```bash
docker-compose up --build
```

Then open http://localhost:5000 and sign in as `admin` / `bugleboy`. Those credentials are set in `docker-compose.yml` for development only.

## Using It

| Address | What it is for |
|---------|----------------|
| `http://bugle-boy` | The 800x480 touchscreen interface: next call, play a sound, turn bugles on or off, edit calls |
| `http://bugle-boy/advanced` | The computer editor: drag calls along the day, edit in a table, manage schedules, replace sounds |

- **The touchscreen needs no password.** Every other device has to sign in. With no `ADMIN_PASSWORD` set, remote access is closed and only the touchscreen works.
- **Playing a sound on the main screen plays it at camp**, wherever the page is open. Listening in the computer editor plays on your own computer.
- **Replacing a sound keeps the original.** Uploads are converted to MP3 and can be matched to the volume of the sound they replace. "Put original back" undoes it.
- **Themes:** Daylight, Modern YMCA and Classic camp. Pick one under Edit schedule on the touchscreen, or in the top bar of the computer editor. The choice applies to both.
- **Two people editing:** the second save is refused rather than overwriting the first.

## Raspberry Pi Installation

Use Ansible (see `ansible/README.md`), or install by hand:

```bash
sudo apt install python3 python3-pip vlc ffmpeg curl
pip3 install -r requirements-pi.txt

sudo tee /etc/bugleboy.env >/dev/null << 'EOF'
FLASK_ENV=production
PORT=80
ADMIN_PASSWORD="choose-a-password"
AUDIO_DEVICE=plughw:CARD=Headphones,DEV=0
DEFAULT_SCHEDULE=2023
EOF
sudo chmod 600 /etc/bugleboy.env

sudo cp bugleboy.service /etc/systemd/system/
sudo systemctl enable --now bugleboy

./kiosk-setup.sh
sudo reboot
```

The service runs as `pi`. `AmbientCapabilities=CAP_NET_BIND_SERVICE` in the unit file is what lets it use port 80.

Don't run the legacy app and the web app together: both would play every call, and the Pi's sound output only accepts one program at a time.

## Your Data

Everything changed through the app is stored in `data/`, which is not in git and is never touched by a deploy:

| Path | Contents |
|------|----------|
| `data/schedules/` | Schedules, copied from `schedules/` the first time the app runs |
| `data/sounds/` | Replaced and added sounds |
| `data/settings.json` | The schedule in use, the theme, and which sounds are replaced |
| `data/analysis.json` | Cached lengths and waveforms, safe to delete |

Back up this folder to keep a camp's changes. Editing `schedules/` in the repo only affects new installs.

Schedule files are lists of calls:

```json
[
  { "name": "Reveille", "time": "07:00 AM", "file": "Reveille" },
  { "name": "Taps", "time": "10:00 PM", "file": "Taps" }
]
```

`file` is a sound's key: `Reveille`, `FirstCall`, `Assembly`, `Recall`, `MessCall`, `Quarters`, `Taps`, `Retreat`, or the name of a sound you added. Retreat appears on the touchscreen once the schedule in use has a call that plays it.

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | `development` or `production` | `development` |
| `HOST` / `PORT` | Address to listen on | `0.0.0.0` / `5000` |
| `ADMIN_USERNAME` | Username for remote access | `admin` |
| `ADMIN_PASSWORD` | Password for remote access | none, which closes remote access |
| `DEFAULT_SCHEDULE` | Schedule to use on the first run | `Default` |
| `DATA_DIR` | Where changes are stored | `data/` |
| `AUDIO_DEVICE` | ALSA device to play through. `aplay -L` lists them | VLC's default |
| `MOCK_AUDIO` | Skip VLC playback | `true` in development |

## Legacy Applications

The original implementations are in the `legacy/` folder. See `legacy/README.md` for details.

## Development

```bash
docker-compose run --rm web sh -c "pip install -r requirements-dev.txt && pytest tests && flake8 --max-line-length 120 app tests"
npm test
```

`npm test` uses Node's built-in test runner, so there is nothing to install.
