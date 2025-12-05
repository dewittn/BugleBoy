# Legacy BugleBoy Applications

This folder contains the original BugleBoy implementations before the web application conversion.

## Files

- **BugleBoy.py** - Python GUI application using GUIZero
- **Orignal Small Basic Script.vbx** - Original Small Basic implementation
- **requirements.txt** - Python dependencies for the GUI app (pip freeze from original Pi)
- **pi-startup.sh** - Original startup script

## Running the Legacy GUI App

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

Note: The legacy app expects MP3 files in the same directory. You may need to copy them from `../sounds/`.
