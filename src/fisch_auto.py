from app_paths import DATA_DIR
import time
from tkinter import ttk, messagebox

import fisch_recovery as recovery


base = recovery.base
_original_send = base.Mouse.send
_auto_app = None


def eligible(target, now):
    released = target.get("_released_at")
    return (
        target["clicked"]
        and released is not None
        and now - released >= .200
        and now - target["seen"] < .09
        and not target.get("_auto_retry_used", False)
    )


def timed_send(mouse, flags, x=0, y=0):
    result = _original_send(mouse, flags, x, y)
    app = _auto_app

    if app is None:
        return result

    now = time.perf_counter()

    if flags == 0x0002:
        with app.lock:
            pending = [
                t for t in app.tracks
                if not t["clicked"]
                and now - t["seen"] < .09
                and now >= t["due"]
            ]
            target = min(
                pending,
                key=lambda t: t["due"],
                default=None,
            )
            mouse._held_target = target

            if target is not None:
                target["_auto_retry_queued"] = False

    elif flags == 0x0004:
        with app.lock:
            target = getattr(
                mouse, "_held_target", None
            )
            if target is not None:
                target["_released_at"] = now
            mouse._held_target = None

    return result


class AutoMenu(recovery.RecoveryMenu):
    def __init__(self, root):
        global _auto_app

        super().__init__(root)
        _auto_app = self

        root.title("Fisch PULL — one automatic retry")

        self.auto_enabled = recovery.menu.tk.BooleanVar(
            value=True
        )
        ttk.Checkbutton(
            self.start.master,
            text=(
                "Allow one automatic retry "
                "if PULL remains visible"
            ),
            variable=self.auto_enabled,
            command=self.cancel_retry,
        ).pack(anchor="w", pady=6)

    def cancel_retry(self):
        if self.auto_enabled.get():
            return

        with self.lock:
            for target in self.tracks:
                if target.get(
                    "_auto_retry_queued", False
                ):
                    target["clicked"] = True
                    target["_auto_retry_queued"] = False

        self.recovery_text.set(
            "Automatic retries disabled."
        )

    def poll(self):
        super().poll()

        if self.quit.is_set():
            return

        if (
            not self.running
            or not self.auto_enabled.get()
            or not self.mouse.active()
        ):
            return

        now = time.perf_counter()

        with self.lock:
            candidates = [
                t for t in self.tracks
                if eligible(t, now)
            ]
            if not candidates:
                return

            target = min(
                candidates,
                key=lambda t: t["_released_at"],
            )

            target["_auto_retry_used"] = True
            target["_auto_retry_queued"] = True
            target["clicked"] = False

            # Preserve the normal delay after rescanning.
            target["due"] = now + self.delay

        self.recovery_text.set(
            "PULL still visible after 200 ms. "
            "One retry scheduled with your normal delay."
        )
        self.emit(
            "automatic_retry",
            "Same tracked button remained visible; "
            "one retry scheduled.",
        )



# FISCH_PULL_DARK_UI_V1
import tkinter as _ui_tk
from tkinter import ttk as _ui_ttk

_ui_old_init = AutoMenu.__init__
_ui_old_emit = AutoMenu.emit


def _ui_destination(app, widget):
    if widget is app.start:
        return "controls"
    if widget is app.counter:
        return "counter"

    variable = (
        str(widget.cget("textvariable"))
        if "textvariable" in widget.keys() else ""
    )

    if variable == str(app.status):
        return "status"
    if variable == str(app.recovery_text):
        return "controls"
    if variable in (
        str(app.area), str(app.saved_message)
    ):
        return "settings"

    kind = widget.winfo_class()
    text = (
        str(widget.cget("text"))
        if "text" in widget.keys() else ""
    )

    if (
        kind in ("TEntry", "TCheckbutton")
        or text.startswith("Delay")
    ):
        return "settings"

    if kind == "TButton":
        if text.startswith(("Select area", "Use whole")):
            return "settings"
        if text.startswith("Rescan"):
            return "controls"
        return "tools"

    return None


def _ui_dark_init(self, root):
    self._ui_retry_count = 0

    style = _ui_ttk.Style(root)
    style.theme_use("clam")

    bg = "#101214"
    panel = "#181c1f"
    edge = "#292f33"
    text = "#eef2f3"
    muted = "#8d989f"
    accent = "#70cbbb"

    style.configure(
        ".",
        background=bg,
        foreground=text,
        font=("Segoe UI", 10),
    )
    style.configure("TFrame", background=bg)
    style.configure(
        "TLabel", background=bg, foreground=text
    )
    style.configure(
        "Muted.TLabel",
        foreground=muted,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Brand.TLabel",
        foreground=text,
        font=("Segoe UI", 17, "bold"),
    )
    style.configure(
        "Accent.TLabel",
        foreground=accent,
        font=("Segoe UI", 9, "bold"),
    )
    style.configure(
        "Value.TLabel", font=("Segoe UI", 18)
    )
    style.configure(
        "TButton",
        background=panel,
        foreground=text,
        bordercolor=edge,
        lightcolor=edge,
        darkcolor=edge,
        padding=(10, 8),
    )
    style.map(
        "TButton",
        background=[
            ("active", "#25332f"),
            ("pressed", "#30483f"),
        ],
        foreground=[("disabled", muted)],
    )
    style.configure(
        "TEntry",
        fieldbackground=panel,
        foreground=text,
        insertcolor=text,
        bordercolor=edge,
        padding=6,
    )
    style.configure(
        "TCheckbutton",
        background=bg,
        foreground=text,
        padding=5,
    )
    style.map(
        "TCheckbutton",
        background=[("active", bg)],
    )
    style.configure(
        "TNotebook", background=bg, borderwidth=0
    )
    style.configure(
        "TNotebook.Tab",
        background=panel,
        foreground=muted,
        padding=(12, 8),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", "#24332f")],
        foreground=[("selected", accent)],
    )
    style.configure("TSeparator", background=edge)

    _ui_old_init(self, root)

    root.title("Fisch Pull")
    root.configure(background=bg)

    height = max(
        560, min(780, root.winfo_screenheight()-90)
    )
    root.geometry(f"370x{height}")

    box = self.start.master
    box.pack_configure(fill="both", expand=True)

    existing = list(box.winfo_children())
    for widget in existing:
        widget.pack_forget()

    header = _ui_ttk.Frame(box)
    header.pack(fill="x", pady=(0, 12))

    _ui_ttk.Label(
        header,
        text="Fisch Pull",
        style="Brand.TLabel",
    ).pack(side="left")

    badge = _ui_tk.StringVar(value="STOPPED")
    _ui_ttk.Label(
        header,
        textvariable=badge,
        style="Accent.TLabel",
    ).pack(side="right")

    _ui_ttk.Separator(box).pack(
        fill="x", pady=(0, 12)
    )

    _ui_ttk.Label(
        box,
        text="PIXEL TRACKING",
        style="Muted.TLabel",
    ).pack(anchor="w")

    status_widget = next(
        (
            w for w in existing
            if _ui_destination(self, w) == "status"
        ),
        None,
    )
    if status_widget:
        status_widget.configure(wraplength=320)
        status_widget.pack(
            in_=box, fill="x", pady=(5, 12)
        )

    _ui_ttk.Label(
        box,
        text="LIVE PULL POSITIONS",
        style="Muted.TLabel",
    ).pack(anchor="w")

    preview = _ui_tk.Canvas(
        box,
        width=326,
        height=112,
        background=panel,
        highlightthickness=1,
        highlightbackground=edge,
    )
    preview.pack(fill="x", pady=(5, 12))

    statistics = _ui_ttk.Frame(box)
    statistics.pack(fill="x", pady=(0, 10))

    left = _ui_ttk.Frame(statistics)
    right = _ui_ttk.Frame(statistics)
    left.pack(side="left", fill="x", expand=True)
    right.pack(side="right")

    _ui_ttk.Label(
        left,
        text="CLICKS SENT",
        style="Muted.TLabel",
    ).pack(anchor="w")

    self.counter.configure(font=("Segoe UI", 11))
    self.counter.pack(
        in_=left, anchor="w", pady=5
    )

    _ui_ttk.Label(
        right,
        text="SESSION TIME",
        style="Muted.TLabel",
    ).pack(anchor="w")

    elapsed = _ui_tk.StringVar(value="00:00:00")
    _ui_ttk.Label(
        right,
        textvariable=elapsed,
        style="Value.TLabel",
    ).pack(anchor="w")

    retry_text = _ui_tk.StringVar(
        value="Retries queued: 0"
    )
    _ui_ttk.Label(
        box,
        textvariable=retry_text,
        style="Muted.TLabel",
    ).pack(anchor="w")

    _ui_ttk.Separator(box).pack(
        fill="x", pady=12
    )

    tabs = _ui_ttk.Notebook(box)
    tabs.pack(fill="both", expand=True)
    places = {}

    for key, title in [
        ("controls", "Controls"),
        ("settings", "Settings"),
        ("tools", "Diagnostics"),
    ]:
        frame = _ui_ttk.Frame(
            tabs, padding=(10, 12)
        )
        tabs.add(frame, text=title)
        places[key] = frame

    for widget in existing:
        destination = _ui_destination(self, widget)
        if destination not in places:
            continue

        if "wraplength" in widget.keys():
            widget.configure(wraplength=292)

        if widget.winfo_class() == "TCheckbutton":
            widget.configure(
                text="One automatic retry for a stuck PULL"
            )

        if widget.winfo_class() == "TEntry":
            widget.pack(
                in_=places[destination],
                anchor="w",
                pady=4,
            )
        else:
            widget.pack(
                in_=places[destination],
                fill="x",
                pady=4,
            )

    _ui_ttk.Label(
        box,
        text=(
            "F1 Start/stop  ·  F5 Area  ·  "
            "F6 Rescan  ·  F7 Snapshot"
        ),
        style="Muted.TLabel",
        wraplength=325,
    ).pack(anchor="w", pady=(12, 0))

    pin = _ui_tk.BooleanVar(value=False)
    _ui_ttk.Checkbutton(
        places["settings"],
        text="Keep menu on top",
        variable=pin,
        command=lambda: root.attributes(
            "-topmost", pin.get()
        ),
    ).pack(anchor="w", pady=6)

    started = time.perf_counter()

    def tick():
        if self.quit.is_set():
            return

        seconds = int(
            time.perf_counter()-started
        )
        elapsed.set(
            f"{seconds//3600:02d}:"
            f"{seconds//60%60:02d}:"
            f"{seconds%60:02d}"
        )
        retry_text.set(
            f"Retries queued: {self._ui_retry_count}"
        )
        badge.set(
            "ACTIVE"
            if self.running and self.mouse.active()
            else (
                "WAITING"
                if self.running else "STOPPED"
            )
        )

        with self.lock:
            region = dict(
                self.region or self.saved_monitor
            )
            targets = [
                dict(t) for t in self.tracks
                if time.perf_counter()-t["seen"] < .09
            ]

        preview.delete("all")
        width = max(1, preview.winfo_width())
        height = max(1, preview.winfo_height())

        preview.create_rectangle(
            5, 5, width-5, height-5,
            outline=edge,
        )

        shown = 0

        for target in targets:
            nx = (
                target["x"]-region["left"]
            ) / region["width"]
            ny = (
                target["y"]-region["top"]
            ) / region["height"]

            if not (0 <= nx <= 1 and 0 <= ny <= 1):
                continue

            x = 17 + nx * max(1, width-34)
            y = 17 + ny * max(1, height-34)

            # Preview colors do not match the click detector.
            fill = (
                "#234950"
                if target["clicked"] else "#37b982"
            )

            preview.create_oval(
                x-13, y-13, x+13, y+13,
                fill=fill,
                outline=accent,
                width=1,
            )
            preview.create_text(
                x, y,
                text="PULL",
                fill="#eef8f3",
                font=("Segoe UI", 6, "bold"),
            )
            shown += 1

        if not shown:
            message = (
                "Waiting for green PULL"
                if self.running else
                "Start to see detected PULL buttons"
            )
            preview.create_text(
                width/2, height/2,
                text=message,
                fill=muted,
                font=("Segoe UI", 9),
            )

        root.after(80, tick)

    root.after(80, tick)


def _ui_dark_emit(self, kind, text=""):
    if kind == "automatic_retry":
        self._ui_retry_count += 1
    return _ui_old_emit(self, kind, text)


AutoMenu.__init__ = _ui_dark_init
AutoMenu.emit = _ui_dark_emit


# FISCH_COMPACT_PANEL_V2
import json as _panel_json
import queue as _panel_queue
import threading as _panel_threading
from pathlib import Path as _PanelPath
import tkinter as _panel_tk
from tkinter import ttk as _panel_ttk
from tkinter import messagebox as _panel_message

_panel_init = globals().get(
    "_ui_old_init", AutoMenu.__init__
)
_panel_stop = AutoMenu.stop
_panel_toggle = AutoMenu.toggle

_PANEL_DIR = DATA_DIR
_PANEL_CONFIG = (
    _PANEL_DIR / "fisch_panel_settings.json"
)
_PANEL_KEYS = (
    "F1", "F2", "F3", "F4", "F10", "F11", "F12"
)


def _panel_vk(name):
    if name not in _PANEL_KEYS:
        raise ValueError(
            "Choose an available function key."
        )
    return 0x6F + int(name[1:])


def _panel_ratio(caught, lost):
    if not caught + lost:
        return "—"
    return f"{100*caught/(caught+lost):.1f}%"


class _ResultGate:
    def __init__(self):
        self.armed = False
        self.clear_since = None
        self.last_kind = None
        self.hits = 0

    def update(self, kind, now):
        if kind is None:
            if self.clear_since is None:
                self.clear_since = now

            if now - self.clear_since >= .75:
                self.armed = True

            self.last_kind = None
            self.hits = 0
            return None

        self.clear_since = None

        if kind == "ambiguous":
            self.armed = False
            self.last_kind = None
            self.hits = 0
            return None

        self.hits = (
            self.hits + 1
            if kind == self.last_kind else 1
        )
        self.last_kind = kind

        if self.armed and self.hits >= 2:
            self.armed = False
            return kind

        return None


def _panel_save(self):
    try:
        data = {'start': self._start_name, 'stop': self._stop_name, 'pinned': self._pin.get(), 'monitor': self.saved_monitor, 'pull_delay_enabled': self._pull_delay_enabled.get()}
        temporary = _PANEL_CONFIG.with_suffix(
            ".json.tmp"
        )
        temporary.write_text(
            _panel_json.dumps(data, indent=2),
            encoding="utf-8",
        )
        temporary.replace(_PANEL_CONFIG)

    except Exception as error:
        self.saved_message.set(
            "Panel settings not saved: " + str(error)
        )


def _panel_apply(self):
    try:
        start = self._start_edit.get()
        stop = self._stop_edit.get()
        _panel_vk(start)
        _panel_vk(stop)

        if start == stop:
            raise ValueError(
                "Start and Stop must use different keys."
            )

        delay = int(self.delay_text.get())

        if not 0 <= delay <= 5000:
            raise ValueError(
                "Delay must be 0–5000 milliseconds."
            )

    except ValueError as error:
        _panel_message.showerror(
            "Settings", str(error)
        )
        return False

    self._start_name = start
    self._stop_name = stop

    with self.lock:
        _delay_set(self, delay)

    self.start.configure(
        text="Start (" + start + ")"
    )
    self._stop_button.configure(
        text="Stop (" + stop + ")"
    )

    self.save_settings()
    _panel_save(self)

    self.recovery_text.set("Hotkeys saved. PULL delay applies automatically.")
    return True


def _panel_start(self):
    if (
        self.running
        or self.selecting
        or not _panel_apply(self)
    ):
        return

    _panel_toggle(self)

    if self.running:
        self._session_at = time.perf_counter()
        self._result_epoch += 1

    self.start.configure(
        text="Start (" + self._start_name + ")"
    )


def _panel_stop_now(self):
    if self._session_at is not None:
        self._session_elapsed += (
            time.perf_counter() - self._session_at
        )
        self._session_at = None

    self._result_epoch += 1
    _panel_stop(self)

    if hasattr(self, "_stop_button"):
        self.start.configure(
            text="Start (" + self._start_name + ")"
        )


def _panel_toggle_now(self):
    if self.running:
        _panel_stop_now(self)
    else:
        _panel_start(self)






def _panel_result_worker(self):
    gate = _ResultGate()
    epoch = -1

    try:
        with base.CAPTURE() as capture:
            monitor = dict(capture.monitors[1])
            scale = min(
                1, 960 / monitor["width"]
            )

            while not self.quit.is_set():
                began = time.perf_counter()

                with self.lock:
                    running = self.running
                    current_epoch = self._result_epoch
                    templates = dict(
                        self._result_templates
                    )

                if epoch != current_epoch:
                    gate = _ResultGate()
                    epoch = current_epoch

                if (
                    not running
                    or len(templates) != 2
                    or not self.mouse.active()
                ):
                    self.quit.wait(.25)
                    continue

                frame = base.np.array(
                    capture.grab(monitor)
                )[:, :, :3]

                gray = base.cv2.cvtColor(
                    frame,
                    base.cv2.COLOR_BGR2GRAY,
                )
                gray = base.cv2.resize(
                    gray,
                    (
                        round(monitor["width"] * scale),
                        round(monitor["height"] * scale),
                    ),
                )

                hits = []

                for kind, template in templates.items():
                    if (
                        template.shape[0] > gray.shape[0]
                        or template.shape[1] > gray.shape[1]
                    ):
                        continue

                    scores = base.cv2.matchTemplate(
                        gray,
                        template,
                        base.cv2.TM_CCOEFF_NORMED,
                    )
                    score = base.cv2.minMaxLoc(
                        scores
                    )[1]

                    if score >= .90:
                        hits.append(kind)

                kind = (
                    hits[0] if len(hits) == 1
                    else (
                        "ambiguous" if hits else None
                    )
                )

                event = gate.update(
                    kind, time.perf_counter()
                )

                with self.lock:
                    valid = (
                        self.running
                        and epoch == self._result_epoch
                    )

                if event and valid:
                    self.emit(
                        "result_" + event, str(epoch)
                    )

                self.quit.wait(
                    max(
                        .01,
                        .25 - (
                            time.perf_counter() - began
                        ),
                    )
                )

    except Exception as error:
        self.emit("result_error", str(error))


def _panel_init_new(self, root):
    self._session_at = None
    self._session_elapsed = 0
    self._result_epoch = 0
    self._result_templates = {}
    self._caught = 0
    self._lost = 0
    self._retry_count = 0
    self._ui_retry_count = 0
    self._start_name = "F3"
    self._stop_name = "F4"
    self._panel_next = 0

    _panel_init(self, root)

    old_box = self.start.master
    old_box.destroy()

    root.title("Fisch Pull")
    root.configure(background="#101214")
    root.geometry("360x680")
    root.resizable(False, True)

    style = _panel_ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        ".",
        background="#101214",
        foreground="#edf2f2",
        font=("Segoe UI", 9),
    )
    style.configure(
        "TFrame", background="#101214"
    )
    style.configure(
        "TLabel",
        background="#101214",
        foreground="#edf2f2",
    )
    style.configure(
        "Muted.TLabel", foreground="#94a0a6"
    )
    style.configure(
        "TButton",
        background="#1c2326",
        foreground="#edf2f2",
        padding=6,
    )
    style.map(
        "TButton",
        background=[("active", "#2a3d36")],
    )
    style.configure(
        "TEntry",
        fieldbackground="#1c2326",
        foreground="#edf2f2",
        insertcolor="white",
    )
    style.configure(
        "TCombobox",
        fieldbackground="#1c2326",
        foreground="#edf2f2",
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#1c2326")],
        foreground=[("readonly", "#edf2f2")],
    )
    style.configure(
        "TCheckbutton",
        background="#101214",
        foreground="#edf2f2",
    )
    style.map(
        "TCheckbutton",
        background=[("active", "#101214")],
    )
    style.configure(
        "TNotebook",
        background="#101214",
        borderwidth=0,
    )
    style.configure(
        "TNotebook.Tab",
        background="#1c2326",
        foreground="#94a0a6",
        padding=(12, 7),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", "#2a3d36")],
        foreground=[("selected", "#70cbbb")],
    )

    box = _panel_ttk.Frame(
        root, padding=14
    )
    box.pack(fill="both", expand=True)

    _panel_ttk.Label(
        box,
        text="Fisch Pull",
        font=("Segoe UI", 17, "bold"),
    ).pack(anchor="w")

    _panel_ttk.Label(
        box,
        textvariable=self.status,
        wraplength=325,
    ).pack(fill="x", pady=5)

    self._clock = _panel_tk.StringVar(
        value="Session 00:00:00"
    )
    _panel_ttk.Label(
        box,
        textvariable=self._clock,
        style="Muted.TLabel",
    ).pack(anchor="w")

    self._mini = _panel_tk.Canvas(
        box,
        height=78,
        bg="#181c1f",
        highlightthickness=1,
        highlightbackground="#293237",
    )
    self._mini.pack(fill="x", pady=8)

    self._stats_text = _panel_tk.StringVar(
        value="Caught 0     Lost 0     Success —"
    )
    _panel_ttk.Label(
        box,
        textvariable=self._stats_text,
        font=("Segoe UI", 11),
    ).pack(anchor="w")

    self._result_note = _panel_tk.StringVar(value='Auto counts require previously saved result templates.')
    _panel_ttk.Label(
        box,
        textvariable=self._result_note,
        wraplength=325,
        style="Muted.TLabel",
    ).pack(anchor="w", pady=4)

    self.counter = _panel_ttk.Label(
        box,
        text="Clicks sent: 0  |  Retries queued: 0",
        style="Muted.TLabel",
    )
    self.counter.pack(
        anchor="w", pady=(0, 6)
    )

    actions = _panel_ttk.Frame(box)
    actions.pack(fill="x", pady=3)

    self.start = _panel_ttk.Button(
        actions,
        text="Start (F3)",
        command=lambda: _panel_start(self),
    )
    self.start.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 3),
    )

    self._stop_button = _panel_ttk.Button(
        actions,
        text="Stop (F4)",
        command=self.stop,
    )
    self._stop_button.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(3, 0),
    )

    tabs = _panel_ttk.Notebook(box)
    tabs.pack(
        fill="both", expand=True, pady=8
    )

    settings = _panel_ttk.Frame(tabs)
    tools = _panel_ttk.Frame(
        tabs, padding=8
    )
    tabs.add(settings, text="Settings")
    tabs.add(tools, text="Diagnostics")

    canvas = _panel_tk.Canvas(
        settings,
        bg="#101214",
        highlightthickness=0,
    )
    scrollbar = _panel_ttk.Scrollbar(
        settings,
        orient="vertical",
        command=canvas.yview,
    )
    scrollbar.pack(
        side="right", fill="y"
    )
    canvas.pack(
        side="left", fill="both", expand=True
    )
    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    form = _panel_ttk.Frame(
        canvas, padding=8
    )
    window = canvas.create_window(
        0, 0, window=form, anchor="nw"
    )
    form.bind(
        "<Configure>",
        lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")
        ),
    )
    canvas.bind(
        "<Configure>",
        lambda event: canvas.itemconfigure(
            window, width=event.width
        ),
    )

    self._pull_delay_enabled = _panel_tk.BooleanVar(value=True)
    _panel_ttk.Checkbutton(form, text="Apply PULL delay",
        variable=self._pull_delay_enabled).pack(anchor="w", pady=4)
    _panel_ttk.Label(
        form,
        text="Delay after PULL appears (ms)",
    ).pack(anchor="w")

    _panel_ttk.Entry(
        form,
        textvariable=self.delay_text,
        width=10,
    ).pack(anchor="w", pady=4)

    keys = _panel_ttk.Frame(form)
    keys.pack(fill="x", pady=3)

    self._start_edit = _panel_tk.StringVar(
        value="F3"
    )
    self._stop_edit = _panel_tk.StringVar(
        value="F4"
    )

    _panel_ttk.Label(
        keys, text="Start "
    ).pack(side="left")
    _panel_ttk.Combobox(
        keys,
        textvariable=self._start_edit,
        values=_PANEL_KEYS,
        state="readonly",
        width=5,
    ).pack(side="left")

    _panel_ttk.Label(
        keys, text="  Stop "
    ).pack(side="left")
    _panel_ttk.Combobox(
        keys,
        textvariable=self._stop_edit,
        values=_PANEL_KEYS,
        state="readonly",
        width=5,
    ).pack(side="left")

    _panel_ttk.Button(
        form,
        text="Apply delay and keys",
        command=lambda: _panel_apply(self),
    ).pack(fill="x", pady=4)

    _panel_ttk.Button(
        form,
        text="Select scan area (F5)",
        command=self.select,
    ).pack(fill="x", pady=3)

    _panel_ttk.Button(
        form,
        text="Use whole primary screen",
        command=self.reset,
    ).pack(fill="x", pady=3)

    _panel_ttk.Label(
        form,
        textvariable=self.area,
        wraplength=280,
        style="Muted.TLabel",
    ).pack(anchor="w")

    _panel_ttk.Checkbutton(
        form,
        text="Retry a stuck PULL once",
        variable=self.auto_enabled,
        command=self.cancel_retry,
    ).pack(anchor="w", pady=4)

    self._pin = _panel_tk.BooleanVar(
        value=False
    )
    _panel_ttk.Checkbutton(
        form,
        text="Keep menu on top",
        variable=self._pin,
        command=lambda: (
            root.attributes(
                "-topmost", self._pin.get()
            ),
            _panel_save(self),
        ),
    ).pack(anchor="w")

    _panel_ttk.Button(
        form,
        text="Rescan current PULL (F6)",
        command=self.rescan,
    ).pack(fill="x", pady=4)




    _panel_ttk.Label(
        form,
        textvariable=self.saved_message,
        wraplength=280,
        style="Muted.TLabel",
    ).pack(anchor="w", pady=4)

    _panel_ttk.Button(
        tools,
        text="Open detector preview",
        command=self.open_diagnostics,
    ).pack(fill="x", pady=3)

    _panel_ttk.Button(
        tools,
        text="Save diagnostic report",
        command=self.save_report,
    ).pack(fill="x", pady=3)

    _panel_ttk.Button(
        tools,
        text="Save snapshot (F7)",
        command=self.manual_snapshot,
    ).pack(fill="x", pady=3)

    _panel_ttk.Label(
        box,
        textvariable=self.recovery_text,
        wraplength=325,
        style="Muted.TLabel",
    ).pack(anchor="w")

    self._panel_footer = _panel_tk.StringVar(
        value="F3 Start · F4 Stop · F5 Area · Esc Quit"
    )
    _panel_ttk.Label(
        box,
        textvariable=self._panel_footer,
        wraplength=325,
        style="Muted.TLabel",
    ).pack(anchor="w", pady=(5, 0))

    try:
        config = (
            _panel_json.loads(
                _PANEL_CONFIG.read_text(
                    encoding="utf-8"
                )
            )
            if _PANEL_CONFIG.exists() else {}
        )
        self._pull_delay_enabled.set(config.get("pull_delay_enabled", True) is not False)

        start = config.get("start", "F3")
        stop = config.get("stop", "F4")
        _panel_vk(start)
        _panel_vk(stop)

        if start != stop:
            self._start_name = start
            self._stop_name = stop
            self._start_edit.set(start)
            self._stop_edit.set(stop)

        self._pin.set(
            config.get("pinned") is True
        )
        root.attributes(
            "-topmost", self._pin.get()
        )

        if config.get("monitor") == self.saved_monitor:
            scale = min(
                1,
                960 / self.saved_monitor["width"],
            )

            for kind in ("caught", "lost"):
                path = _PANEL_DIR / (
                    "fisch_result_" + kind + ".png"
                )
                image = (
                    base.cv2.imread(
                        str(path),
                        base.cv2.IMREAD_GRAYSCALE,
                    )
                    if path.exists() else None
                )

                if (
                    image is not None
                    and image.size
                    and float(image.std()) >= 8
                ):
                    h, w = image.shape
                    self._result_templates[kind] = (
                        base.cv2.resize(
                            image,
                            (
                                max(12, round(w*scale)),
                                max(6, round(h*scale)),
                            ),
                        )
                    )

    except Exception:
        self.saved_message.set(
            "Panel defaults loaded. "
            "Check calibration and keys."
        )

    if len(self._result_templates) == 2:
        self._result_note.set(
            "Automatic result-message counts ready."
        )

    self.start.configure(
        text="Start (" + self._start_name + ")"
    )
    self._stop_button.configure(
        text="Stop (" + self._stop_name + ")"
    )

    _panel_threading.Thread(
        target=lambda: _panel_result_worker(self),
        daemon=True,
    ).start()


def _panel_poll(self):
    if self.quit.is_set():
        return

    while True:
        try:
            kind, text = self.events.get_nowait()
        except _panel_queue.Empty:
            break

        if kind == "click":
            self.count += 1

        elif kind == "automatic_retry":
            self._retry_count += 1

        elif kind in (
            "result_caught", "result_lost"
        ):
            if (
                self.running
                and text == str(self._result_epoch)
            ):
                if kind == "result_caught":
                    self._caught += 1
                else:
                    self._lost += 1

        elif kind == "result_error":
            self._result_note.set(
                "Auto count unavailable: " + text
            )

        elif kind == "error":
            self.stop()
            self.start.configure(state="disabled")
            self.status.set(
                "Input/capture error. "
                "Restart after resolving it."
            )
            _panel_message.showerror(
                "Fisch Pull", text
            )

    while True:
        try:
            self.recovery_text.set(
                self.notices.get_nowait()
            )
        except _panel_queue.Empty:
            break

    active = self.mouse.active()
    focused = self.root.focus_get()
    editing = (
        not active
        and focused is not None
        and focused.winfo_class()
        in ("TEntry", "TCombobox", "Entry")
    )

    actions = [(_panel_vk(self._start_name), lambda: _panel_start(self)), (_panel_vk(self._stop_name), self.stop), (116, self.select), (117, self.rescan), (118, self.manual_snapshot), (27, self.close)]

    for key, action in actions:
        down = bool(
            self.mouse.api.GetAsyncKeyState(key)
            & 0x8000
        )
        previous = self.keys.get(key, False)
        self.keys[key] = down

        if (
            down
            and not previous
            and not self.selecting
            and not editing
        ):
            action()
            if self.quit.is_set():
                return

    now = time.perf_counter()
    active = self.mouse.active()

    if (
        self.running
        and active
        and self.auto_enabled.get()
    ):
        with self.lock:
            candidates = [
                t for t in self.tracks
                if eligible(t, now)
            ]

            if candidates:
                target = min(
                    candidates,
                    key=lambda t: t["_released_at"],
                )
                target.update(
                    _auto_retry_used=True,
                    _auto_retry_queued=True,
                    clicked=False,
                    due=now + self.delay,
                )

        if candidates:
            self.emit(
                "automatic_retry",
                "One normal-delay retry scheduled.",
            )

    with self.lock:
        ids = {
            id(t) for t in self.tracks
        }
        stuck = [
            id(t) for t in self.tracks
            if now-t["seen"] < .09
            and now > t["due"] + .8
        ]

    self.stalled.intersection_update(ids)
    fresh = [
        identity for identity in stuck
        if identity not in self.stalled
    ]

    if (
        self.running
        and fresh
        and now-self.last_auto_snapshot >= 5
    ):
        self.stalled.update(fresh)
        self.last_auto_snapshot = now
        self.request_snapshot(
            "PULL remained visible after deadline"
        )

    if now >= self._panel_next:
        self._panel_next = now + .10

        elapsed = self._session_elapsed + (
            now-self._session_at
            if self._session_at is not None else 0
        )
        seconds = int(elapsed)

        self._clock.set(
            f"Session {seconds//3600:02d}:"
            f"{seconds//60%60:02d}:"
            f"{seconds%60:02d}"
        )
        self._stats_text.set(
            f"Caught {self._caught}     "
            f"Lost {self._lost}     "
            "Success "
            + _panel_ratio(
                self._caught, self._lost
            )
        )
        self.counter.configure(
            text=(
                f"Clicks sent: {self.count}  |  "
                f"Retries queued: {self._retry_count}"
            )
        )
        self._panel_footer.set(
            f"{self._start_name} Start · "
            f"{self._stop_name} Stop · "
            "F5 Area · Esc Quit"
        )

        with self.lock:
            region = dict(
                self.region or self.saved_monitor
            )
            targets = [
                dict(t) for t in self.tracks
                if now-t["seen"] < .09
            ]

        if self.running:
            self.status.set(
                "Paused: return to Roblox."
                if not active else (
                    "Tracking green PULL."
                    if targets else
                    "Scanning for green PULL."
                )
            )

        canvas = self._mini
        canvas.delete("all")

        width = max(1, canvas.winfo_width())
        height = max(1, canvas.winfo_height())
        shown = 0

        for target in targets:
            nx = (
                target["x"]-region["left"]
            ) / region["width"]
            ny = (
                target["y"]-region["top"]
            ) / region["height"]

            if not (
                0 <= nx <= 1
                and 0 <= ny <= 1
            ):
                continue

            x = 15 + nx*(width-30)
            y = 15 + ny*(height-30)

            canvas.create_oval(
                x-12, y-12, x+12, y+12,
                fill=(
                    "#234950"
                    if target["clicked"]
                    else "#37b982"
                ),
                outline="#70cbbb",
            )
            canvas.create_text(
                x, y,
                text="PULL",
                fill="white",
                font=("Segoe UI", 6, "bold"),
            )
            shown += 1

        if not shown:
            canvas.create_text(
                width/2, height/2,
                text=(
                    "Waiting for PULL"
                    if self.running else "Stopped"
                ),
                fill="#94a0a6",
            )

        if self.preview_enabled.is_set():
            with self.diag_lock:
                frame = self.preview_frame
                ms = self.scan_ms
                count = self.matches

            self.diag_text.set(
                f"Detector {ms:.1f} ms | "
                f"recognized {count} | "
                f"clicks {self.count}"
            )

            if frame is not None:
                try:
                    ok, encoded = (
                        base.cv2.imencode(".ppm", frame)
                    )
                    if ok:
                        photo = _panel_tk.PhotoImage(
                            data=encoded.tobytes(),
                            format="PPM",
                        )
                        self.preview_label.configure(
                            image=photo, text=""
                        )
                        self.preview_label.image = photo

                except Exception as error:
                    self.diag_text.set(str(error))

    self.root.after(40, self.poll)


AutoMenu.__init__ = _panel_init_new
AutoMenu.stop = _panel_stop_now
AutoMenu.toggle = _panel_toggle_now
AutoMenu.poll = _panel_poll


# FISCH_LIVE_DELAY_V1
_delay_previous_init = AutoMenu.__init__



def _delay_set(self, milliseconds):
    delay = milliseconds / 1000
    now = time.perf_counter()

    with self.lock:
        self.delay = delay

        for target in self.tracks:
            if not target["clicked"]:
                origin = target.get("_hover_since")
                target["due"] = (
                    origin if origin is not None else now
                ) + max(.025, delay)

    if hasattr(self, "_delay_feedback"):
        self._delay_feedback.set(
            f"{milliseconds} ms on the verified "
            "PULL before clicking. Auto-applied."
        )



def _delay_commit(self):
    self._delay_job = None

    if self.quit.is_set():
        return

    try:
        value = int(self.delay_text.get())
        if not 0 <= value <= 5000:
            raise ValueError

    except ValueError:
        self._delay_feedback.set(
            "Enter 0–5000 whole milliseconds. "
            "Last valid delay stays active."
        )
        return

    _delay_set(self, value)
    self.save_settings()
    _panel_save(self)


def _delay_changed(self, *unused):
    if self._delay_job is not None:
        self.root.after_cancel(self._delay_job)

    self._delay_job = self.root.after(
        250, lambda: _delay_commit(self)
    )


def _delay_init(self, root):
    _delay_previous_init(self, root)

    self._delay_job = None
    self._delay_feedback = _panel_tk.StringVar()

    if hasattr(self, "_pull_delay_enabled"):
        self._pull_delay_enabled.set(True)

    widgets = list(root.winfo_children())
    entry = None

    while widgets:
        widget = widgets.pop()
        widgets.extend(widget.winfo_children())

        keys = widget.keys()
        text = (
            str(widget.cget("text"))
            if "text" in keys else ""
        )

        if (
            widget.winfo_class() == "TCheckbutton"
            and text == "Apply PULL delay"
        ):
            widget.destroy()

        elif (
            widget.winfo_class() == "TButton"
            and text == "Apply delay and keys"
        ):
            widget.configure(text="Apply hotkeys")

        elif (
            widget.winfo_class() == "TEntry"
            and str(widget.cget("textvariable"))
            == str(self.delay_text)
        ):
            entry = widget

    if entry is not None:
        _panel_ttk.Label(
            entry.master,
            textvariable=self._delay_feedback,
            wraplength=275,
            style="Muted.TLabel",
        ).pack(
            after=entry,
            anchor="w",
            pady=(0, 4),
        )

    self.delay_text.trace_add(
        "write",
        lambda *args: _delay_changed(self, *args),
    )
    _delay_commit(self)


AutoMenu.__init__ = _delay_init


# FISCH_HOVER_UI_V1
_hover_old_init = AutoMenu.__init__


def _hover_ui_init(self, root):
    _hover_old_init(self, root)
    widgets = list(root.winfo_children())

    while widgets:
        widget = widgets.pop()
        widgets.extend(widget.winfo_children())

        if (
            "text" in widget.keys()
            and str(widget.cget("text")).startswith(
                "Delay after PULL"
            )
        ):
            widget.configure(
                text="Hover on PULL before clicking (ms)"
            )


AutoMenu.__init__ = _hover_ui_init


if __name__ == "__main__":
    try:
        base.Mouse.send = timed_send
        base.detect = recovery.detect_with_snapshots
        base.App = AutoMenu
        base.main()

    except Exception:
        import traceback
        messagebox.showerror(
            "Fisch PULL",
            traceback.format_exc(),
        )