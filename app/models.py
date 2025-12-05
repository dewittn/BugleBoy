"""Data models for BugleBoy."""

import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Optional


@dataclass
class ScheduleEntry:
    """A single entry in the bugle schedule."""
    name: str
    time: str
    file: str

    def to_dict(self):
        return asdict(self)


class ScheduleManager:
    """Manages schedule files (JSON-backed storage)."""

    def __init__(self, schedule_dir: Path):
        self.schedule_dir = Path(schedule_dir)

    def get_schedule_files(self) -> List[str]:
        """Get list of available schedule files."""
        if not self.schedule_dir.exists():
            return []
        return sorted([f.name for f in self.schedule_dir.glob('*.json')])

    def load_schedule(self, filename: str) -> List[ScheduleEntry]:
        """Load schedule from JSON file."""
        filepath = self.schedule_dir / filename
        if not filepath.exists():
            return []

        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            return [ScheduleEntry(**entry) for entry in data]
        except (json.JSONDecodeError, KeyError) as e:
            return []

    def save_schedule(self, filename: str, entries: List[ScheduleEntry]):
        """Save schedule to JSON file."""
        filepath = self.schedule_dir / filename
        data = [entry.to_dict() for entry in entries]

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def add_entry(self, filename: str, entry: ScheduleEntry):
        """Add an entry to a schedule."""
        entries = self.load_schedule(filename)
        entries.append(entry)
        # Sort by time
        entries.sort(key=lambda e: self._parse_time(e.time))
        self.save_schedule(filename, entries)

    def update_entry(self, filename: str, index: int, entry: ScheduleEntry):
        """Update an entry in a schedule."""
        entries = self.load_schedule(filename)
        if 0 <= index < len(entries):
            entries[index] = entry
            entries.sort(key=lambda e: self._parse_time(e.time))
            self.save_schedule(filename, entries)

    def delete_entry(self, filename: str, index: int):
        """Delete an entry from a schedule."""
        entries = self.load_schedule(filename)
        if 0 <= index < len(entries):
            entries.pop(index)
            self.save_schedule(filename, entries)

    def create_schedule(self, filename: str):
        """Create a new empty schedule file."""
        if not filename.endswith('.json'):
            filename += '.json'
        self.save_schedule(filename, [])

    def delete_schedule(self, filename: str):
        """Delete a schedule file."""
        filepath = self.schedule_dir / filename
        if filepath.exists():
            filepath.unlink()

    def _parse_time(self, time_str: str) -> tuple:
        """Parse time string for sorting (e.g., '07:00 AM' -> (0, 7, 0))."""
        try:
            parts = time_str.split()
            time_parts = parts[0].split(':')
            hour = int(time_parts[0])
            minute = int(time_parts[1])
            is_pm = parts[1].upper() == 'PM'

            if is_pm and hour != 12:
                hour += 12
            elif not is_pm and hour == 12:
                hour = 0

            return (hour, minute)
        except (IndexError, ValueError):
            return (0, 0)
