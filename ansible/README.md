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

Edit `group_vars/bugleboy.yml` to customize:

```yaml
bugleboy_admin_username: admin
bugleboy_admin_password: your-secure-password
bugleboy_default_schedule: defualt.json
bugleboy_kiosk_mode: true
```

## Usage

1. Ensure your Pi is accessible via SSH as `bugle-boy`:

   ```bash
   # Add to /etc/hosts or use IP address
   ssh pi@bugle-boy
   ```

2. Deploy the web application:

   ```bash
   cd ansible
   ansible-playbook -i inventory.ini deploy.yml
   ```

3. Or with a specific password:

   ```bash
   ansible-playbook -i inventory.ini deploy.yml \
     -e "bugleboy_admin_password=mysecretpassword"
   ```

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

1. Installs Python 3, pip, and VLC
2. Copies application files to `/home/pi/BugleBoy`
3. Installs Python dependencies
4. Creates and enables systemd service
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
- Main UI: http://bugle-boy:5000
- Admin: http://bugle-boy:5000/admin

### Legacy GUI
- Runs automatically on desktop login
- Full screen mode enabled by default

Reboot the Pi to apply changes:

```bash
ssh pi@bugle-boy 'sudo reboot'
```
