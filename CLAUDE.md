# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

BugleBoy is an application that plays bugle calls on a schedule, designed to run on a Raspberry Pi at summer camps. There are two versions:

1. **Legacy GUI App** (`BugleBoy.py`) - GUIZero-based desktop application
2. **Web App** (`app/`) - Flask-based web application with admin interface

## Running the Application

### Web Application (Recommended)

```bash
# Development (with Docker)
docker-compose up

# Production (on Raspberry Pi)
FLASK_ENV=production python3 run.py

# Run tests
pytest tests/
```

Access the app at `http://localhost:5000` and admin at `http://localhost:5000/admin` (default: admin/bugleboy).

### Legacy GUI Application

```bash
python3 BugleBoy.py              # Standard run
python3 BugleBoy.py full         # Full screen mode
python3 BugleBoy.py full 2023.json  # Custom schedule
```

## Project Structure

```
BugleBoy/
├── app/                    # Web application
│   ├── __init__.py        # Flask app factory
│   ├── config.py          # Configuration classes
│   ├── admin.py           # Flask-Admin setup
│   ├── models.py          # Schedule data models
│   ├── routes/            # API and web routes
│   ├── services/          # Audio and scheduler services
│   ├── templates/         # Jinja2 templates
│   └── static/            # CSS and JavaScript
├── tests/                  # Pytest tests
├── schedules/              # JSON schedule files
├── *.mp3                   # Sound files
├── BugleBoy.py            # Legacy GUI app
├── run.py                  # Web app entry point
├── Dockerfile              # Docker configuration
└── bugleboy.service        # Systemd service file
```

## Web App Architecture

- **Flask** with app factory pattern
- **APScheduler** for background scheduling (checks every second)
- **VLC** for audio playback (with mock mode for development)
- **Flask-Admin** for schedule management
- **Polling** (not WebSocket) for UI updates - simpler and more stable for 24/7 operation

### Key Services

- `app/services/audio.py` - VLC wrapper with `MOCK_AUDIO` support
- `app/services/scheduler.py` - Background scheduler that triggers bugle calls

### API Endpoints

- `GET /api/status` - Current time, schedule, enabled state
- `POST /api/toggle` - Toggle scheduler on/off
- `POST /api/play/<sound>` - Play a specific sound
- `POST /api/system/restart` - Restart Pi
- `POST /api/system/shutdown` - Shutdown Pi

## Configuration

Environment variables:
- `FLASK_ENV` - development/production
- `MOCK_AUDIO` - true/false (skip VLC in dev)
- `ADMIN_USERNAME` / `ADMIN_PASSWORD` - Admin credentials
- `DEFAULT_SCHEDULE` - Schedule file to load (default: defualt.json)

## Schedule System

Schedules are JSON files in `schedules/` directory:
```json
[
  { "name": "Reveille", "time": "07:00 AM", "file": "Reveille" }
]
```

- `file` refers to a key in the sounds dictionary, not the actual filename

## Deployment (Raspberry Pi)

```bash
# Install service
sudo cp bugleboy.service /etc/systemd/system/
sudo systemctl enable bugleboy
sudo systemctl start bugleboy

# Setup kiosk mode
chmod +x kiosk-setup.sh
./kiosk-setup.sh
```
