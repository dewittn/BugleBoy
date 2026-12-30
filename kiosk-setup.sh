#!/bin/bash
set -e

project_dir="$(cd "$(dirname "$0")" && pwd)"
autostart_dir="$HOME/.config/lxsession/LXDE-pi"

mkdir -p "$autostart_dir"
if [ -f "$autostart_dir/autostart" ]; then
  cp "$autostart_dir/autostart" "$autostart_dir/autostart.backup"
fi

cat > "$autostart_dir/autostart" << EOF
@lxpanel --profile LXDE-pi
@pcmanfm --desktop --profile LXDE-pi
@xscreensaver -no-splash
@$project_dir/kiosk.sh http://localhost
EOF

echo "Kiosk mode configured. Reboot to apply it."
