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
    button_label: str
    description: str
    accent: str


PRESETS = (
    HarpoonPreset('halibut', 'Halibut Harpoon Gun', 'green', 'green PULL', 'Green PULL buttons', '#37b982'),
    HarpoonPreset('great_dream_waker', 'Great Dream Waker', 'dream', 'PULL! or CURSE!', 'CURSE! first, then PULL!; dim/bright green supported', '#65ddff'),
    HarpoonPreset('crystal_crasher', 'Crystal Crasher', 'crystal', 'gold/orange PULL!', 'Gold/orange PULL! and PULL! (2) buttons', '#ffbc63'),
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


def format_status(text, preset):
    """Translate legacy engine messages without changing timing or click logic."""
    if 'green PULL' in text:
        return preset.label + ': ' + text.replace('green PULL', preset.button_label)
    return text


class PresetStatus:
    """Keep the existing Tk variable, formatting each update using the live preset."""
    def __init__(self, variable, selection):
        self.variable = variable
        self.selection = selection

    def set(self, text):
        self.variable.set(format_status(text, self.selection.current()))

    def __getattr__(self, name):
        return getattr(self.variable, name)

    def __str__(self):
        return str(self.variable)


class PresetPreview:
    """Render the live target preview with the selected harpoon's appearance."""
    def __init__(self, canvas, selection):
        self.canvas = canvas
        self.selection = selection

    def create_oval(self, *args, **options):
        preset = self.selection.current()
        options['outline'] = preset.accent
        if options.get('fill') != '#234950':
            options['fill'] = preset.accent
        return self.canvas.create_oval(*args, **options)

    def create_text(self, *args, **options):
        preset = self.selection.current()
        if options.get('text') == 'PULL' and preset.detector in ('crystal','dream'):
            options['text'] = 'PULL!'
        elif options.get('text') in ('Waiting for PULL', 'Waiting for green PULL'):
            options['text'] = 'Waiting for ' + preset.button_label
        return self.canvas.create_text(*args, **options)

    def __getattr__(self, name):
        return getattr(self.canvas, name)


def change_preset(app, selection, key):
    # Invalidate old targets and pending clicks; switching never starts a session.
    app.stop()
    selection.select(key)
    app.status.set(selection.current().label + ' selected. Stopped.')
    if hasattr(app, 'harpoon_description'):
        app.harpoon_description.set(selection.current().description)


def add_preset_menu(app, selection):
    from tkinter import ttk, messagebox, StringVar
    app.harpoon_selection = selection
    if not isinstance(app.status, PresetStatus):
        app.status = PresetStatus(app.status, selection)
    if hasattr(app, '_mini') and not isinstance(app._mini, PresetPreview):
        app._mini = PresetPreview(app._mini, selection)
    actions = app.start.master
    box = actions.master
    row = ttk.Frame(box)
    row.pack(fill='x', pady=(5, 3), before=actions)
    app.harpoon_description = StringVar(app.root, value=selection.current().description)
    ttk.Label(box, textvariable=app.harpoon_description, wraplength=325).pack(fill='x', before=actions)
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
