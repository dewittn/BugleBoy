# BugleBoy Ansible Deployment

Deploy BugleBoy to a Raspberry Pi using Ansible.

## Prerequisites

- Ansible installed on your local machine
- SSH access to the Raspberry Pi
- The Pi should have Raspbian/Raspberry Pi OS installed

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

2. Run the playbook:

   ```bash
   cd ansible
   ansible-playbook -i inventory.ini deploy.yml
   ```

3. Or with a specific password:

   ```bash
   ansible-playbook -i inventory.ini deploy.yml \
     -e "bugleboy_admin_password=mysecretpassword"
   ```

## What the Playbook Does

1. Installs Python 3, pip, and VLC
2. Copies application files to `/home/pi/BugleBoy`
3. Installs Python dependencies
4. Creates and enables systemd service
5. Configures Chromium kiosk mode (optional)
6. Disables screen blanking

## Post-Deployment

- Main UI: http://bugle-boy:5000
- Admin: http://bugle-boy:5000/admin

Reboot the Pi to start kiosk mode:

```bash
ssh pi@bugle-boy 'sudo reboot'
```
