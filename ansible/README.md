# BugleBoy Ansible Deployment

Deploy BugleBoy to a Raspberry Pi using Ansible.

## Prerequisites

- Ansible installed on your local machine
- SSH access to the Raspberry Pi
- The Pi should have Raspbian/Raspberry Pi OS installed

## Available Playbooks

| Playbook | Description |
|----------|-------------|
| `deploy.yml` | Deploy the web application (recommended) |
| `deploy-legacy.yml` | Deploy the legacy GUI application |
| `remove-legacy.yml` | Remove a legacy installation |

## Configuration

Settings are in `group_vars/bugleboy.yml`. The remote-access password comes from the `BUGLEBOY_ADMIN_PASSWORD` environment variable, and the deploy stops if it is missing.

`bugleboy_default_schedule` only matters on the first deploy. After that the app remembers the schedule chosen in it.

`bugleboy_audio_device` is the headphone jack. For HDMI, use `plughw:CARD=b1,DEV=0`.

## Usage

```bash
cd ansible
read -rs BUGLEBOY_ADMIN_PASSWORD && export BUGLEBOY_ADMIN_PASSWORD
ansible-playbook -i inventory.ini deploy.yml
```

### Switching from the legacy app

The first deploy replaces `~/.config/lxsession/LXDE-pi/autostart`, which is what starts the legacy app, and keeps a backup beside it. The legacy app keeps running until the Pi restarts, and both would play calls until then, so restart straight after deploying:

```bash
ssh pi@bugle-boy 'sudo reboot'
```

To go back, disable the service with `sudo systemctl disable --now bugleboy`, restore the autostart backup, and restart. The legacy app's own folder is not touched.

### Legacy GUI Application

To deploy the original GUIZero desktop application instead:

```bash
ansible-playbook -i inventory.ini deploy-legacy.yml
```

To remove a legacy installation:

```bash
ansible-playbook -i inventory.ini remove-legacy.yml
```

## What Each Playbook Does

### deploy.yml (Web Application)

1. Installs Python 3, pip, VLC and ffmpeg
2. Copies application files to `/home/pi/BugleBoy`, leaving its `data/` folder alone
3. Installs Python dependencies
4. Writes `/etc/bugleboy.env`, then creates and enables the systemd service on port 80
5. Configures Chromium kiosk mode (optional)

### deploy-legacy.yml (GUI Application)

1. Installs Python 3, pip, VLC, and X11/LXDE
2. Copies legacy app, sounds, and schedules
3. Installs guizero, python-vlc, tendo
4. Creates desktop autostart entry

### remove-legacy.yml

1. Stops any running BugleBoy process
2. Removes autostart entry
3. Removes application directory
4. Optionally uninstalls Python packages

## Post-Deployment

### Web Application
- Touchscreen interface: http://bugle-boy
- Computer editor: http://bugle-boy/advanced

### Legacy GUI
- Runs automatically on desktop login
- Full screen mode enabled by default

Reboot the Pi to apply changes:

```bash
ssh pi@bugle-boy 'sudo reboot'
```
