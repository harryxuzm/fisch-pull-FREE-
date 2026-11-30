"""Saved harpoon choices. Add future harpoons to PRESETS and their detector route."""
from dataclasses import dataclass
import json
from pathlib import Path
import threading


@dataclass(frozen=True)
class HarpoonPreset:
    key: str
    label: str
    detector: str


PRESETS = (
    HarpoonPreset('halibut', 'Halibut Harpoon Gun', 'green'),
    HarpoonPreset('crystal_crasher', 'Crystal Crasher', 'crystal'),
)
BY_KEY = {preset.key: preset for preset in PRESETS}


class PresetSelection:
    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self._key = PRESETS[0].key
        try:
            saved = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(saved, dict) and saved.get('harpoon') in BY_KEY:
                self._key = saved['harpoon']
        except (OSError, ValueError, TypeError):
            pass

    def current(self):
        with self._lock:
            return BY_KEY[self._key]

    def detector(self):
        return self.current().detector

    def select(self, key):
        if key not in BY_KEY:
            raise ValueError('Unknown harpoon preset.')
        # Save before publishing a change to the detector thread.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix('.tmp')
        temporary.write_text(json.dumps({'harpoon': key}, indent=2), encoding='utf-8')
        temporary.replace(self.path)
        with self._lock:
            self._key = key


def change_preset(app, selection, key):
    # Invalidate old targets and pending clicks; switching never starts a session.
    app.stop()
    selection.select(key)
    app.status.set(selection.current().label + ' selected. Stopped.')


def add_preset_menu(app, selection):
    from tkinter import ttk, messagebox
    actions = app.start.master
    box = actions.master
    row = ttk.Frame(box)
    row.pack(fill='x', pady=(5, 3), before=actions)
    ttk.Label(row, text='Harpoon gun').pack(side='left', padx=(0, 8))
    combo = ttk.Combobox(row, state='readonly',
                         values=[preset.label for preset in PRESETS])
    combo.set(selection.current().label)
    combo.pack(side='left', fill='x', expand=True)

    def selected(event=None):
        preset = next(item for item in PRESETS if item.label == combo.get())
        try:
            change_preset(app, selection, preset.key)
        except (OSError, ValueError) as error:
            combo.set(selection.current().label)
            messagebox.showerror('Harpoon preset', 'Could not save preset: '+str(error), parent=app.root)
    combo.bind('<<ComboboxSelected>>', selected)
    app.harpoon_menu = combo
