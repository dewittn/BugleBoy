#!/bin/bash
# BugleBoy Kiosk Mode Setup Script
# Run this on the Raspberry Pi to configure kiosk mode

set -e

echo "=== BugleBoy Kiosk Setup ==="

# Disable screen blanking
echo "Disabling screen blanking..."
sudo raspi-config nonint do_blanking 1

# Create autostart directory if it doesn't exist
mkdir -p ~/.config/lxsession/LXDE-pi

# Create autostart file for kiosk mode
echo "Configuring Chromium kiosk mode..."
cat > ~/.config/lxsession/LXDE-pi/autostart << 'EOF'
@lxpanel --profile LXDE-pi
@pcmanfm --desktop --profile LXDE-pi
@xset s off
@xset -dpms
@xset s noblank
@chromium-browser --kiosk --noerrdialogs --disable-infobars --disable-session-crashed-bubble --disable-restore-session-state http://localhost:5000
EOF

echo "Kiosk mode configured!"
echo ""
echo "To start BugleBoy on boot, run:"
echo "  sudo systemctl enable bugleboy"
echo "  sudo systemctl start bugleboy"
echo ""
echo "Reboot to apply changes."
