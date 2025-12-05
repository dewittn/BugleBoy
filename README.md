# BugleBoy

By Nelson de Witt

BugleBoy plays bugle calls on a schedule, designed for [Camp Frank A. Day](https://www.wsymca.org/camps/frank-a-day). It runs on a Raspberry Pi with a touchscreen in kiosk mode.

## Versions

- **Web Application** (`app/`) - Flask-based web app with admin interface (recommended)
- **Legacy GUI** (`BugleBoy.py`) - Original GUIZero desktop application

## Quick Start (Docker)

The easiest way to run BugleBoy for development:

```bash
docker-compose up
```

Then open:
- Main UI: http://localhost:5000
- Admin: http://localhost:5000/admin (username: `admin`, password: `bugleboy`)

## Raspberry Pi Installation

### Prerequisites

```bash
# Install Python 3 and VLC
sudo apt update
sudo apt install python3 python3-pip vlc

# Install Python dependencies
pip3 install -r requirements-pi.txt
```

### Running the Web Application

```bash
# Development mode
python3 run.py

# Production mode
FLASK_ENV=production python3 run.py
```

### Running as a Service

```bash
# Copy service file
sudo cp bugleboy.service /etc/systemd/system/

# Edit the service file to set your admin password
sudo nano /etc/systemd/system/bugleboy.service

# Enable and start
sudo systemctl enable bugleboy
sudo systemctl start bugleboy

# Check status
sudo systemctl status bugleboy
```

### Kiosk Mode Setup

To run Chromium in kiosk mode pointing to BugleBoy:

```bash
chmod +x kiosk-setup.sh
./kiosk-setup.sh
sudo reboot
```

## Web Application Features

- **Main Interface**: 800x480 touch-friendly display showing schedule and controls
- **Admin Interface**: Password-protected schedule management at `/admin`
- **Background Scheduler**: Plays bugle calls automatically at scheduled times
- **Manual Controls**: Play any sound on demand, toggle scheduler on/off
- **System Controls**: Restart/shutdown buttons for the Raspberry Pi

## Schedule Management

Schedules are JSON files in the `schedules/` directory:

```json
[
  { "name": "Reveille", "time": "07:00 AM", "file": "Reveille" },
  { "name": "Taps", "time": "10:00 PM", "file": "Taps" }
]
```

Edit schedules through the admin interface at `/admin`, or modify the JSON files directly.

## Available Sounds

- Reveille
- FirstCall
- Assembly
- Recall
- MessCall
- Quarters
- Taps

## Configuration

Environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | `development` or `production` | `development` |
| `MOCK_AUDIO` | Skip VLC playback (for testing) | `false` |
| `ADMIN_USERNAME` | Admin login username | `admin` |
| `ADMIN_PASSWORD` | Admin login password | `bugleboy` |
| `DEFAULT_SCHEDULE` | Schedule file to load | `defualt.json` |

## Legacy GUI Application

The original desktop application is still available:

```bash
# Install dependencies
pip3 install guizero python-vlc tendo

# Run
python3 BugleBoy.py

# Full screen mode
python3 BugleBoy.py full

# With custom schedule
python3 BugleBoy.py full 2023.json
```

## Project Structure

```
BugleBoy/
├── app/                    # Flask web application
│   ├── routes/             # API and web routes
│   ├── services/           # Audio and scheduler services
│   ├── templates/          # HTML templates
│   └── static/             # CSS and JavaScript
├── schedules/              # JSON schedule files
├── tests/                  # Test suite
├── *.mp3                   # Sound files
├── BugleBoy.py            # Legacy GUI application
├── run.py                  # Web app entry point
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose setup
└── bugleboy.service        # Systemd service file
```

## Development

```bash
# Run with Docker (recommended)
docker-compose up

# Run tests
pip install -r requirements-dev.txt
pytest tests/

# View logs
docker-compose logs -f
```
