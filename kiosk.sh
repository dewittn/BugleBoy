#!/bin/bash

url="${1:-http://localhost}"

until curl --silent --output /dev/null "$url"; do
  sleep 1
done

exec chromium-browser --kiosk --noerrdialogs --disable-infobars --disable-session-crashed-bubble --disable-restore-session-state "$url"
