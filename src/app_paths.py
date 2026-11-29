"""Writable user data never belongs in the frozen executable directory."""
import json
import os
from pathlib import Path
import shutil

LOCAL = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
DATA_DIR = LOCAL / 'FischPull'
DATA_DIR.mkdir(parents=True, exist_ok=True)


def migrate_legacy():
    legacy = LOCAL / 'FischPullApp'
    names = ('fisch_settings.json', 'fisch_panel_settings.json',
             'fisch_result_caught.png', 'fisch_result_lost.png')
    migrated = []
    for name in names:
        source, destination = legacy / name, DATA_DIR / name
        if not source.is_file() or destination.exists():
            continue
        try:
            if source.suffix == '.json' and not isinstance(json.loads(source.read_text(encoding='utf-8')), dict):
                continue
            shutil.copy2(source, destination)
            migrated.append(name)
        except (OSError, ValueError):
            # Migration must not prevent a fresh app from starting.
            continue
    return migrated
