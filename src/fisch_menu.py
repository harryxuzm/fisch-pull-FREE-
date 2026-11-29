from app_paths import DATA_DIR
import json
import threading
import time
from collections import deque
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

import fisch_tracking as base


SETTINGS = DATA_DIR / 'fisch_settings.json'
REPORT = DATA_DIR / 'fisch_diagnostics.json'

_original_detect = base.detect
_app = None


def valid_settings(data, monitor):
    if not isinstance(data, dict):
        return 200, None

    delay = data.get("delay_ms", 200)
    if type(delay) is not int or not 0 <= delay <= 5000:
        delay = 200

    region = data.get("region")
    if data.get("monitor") != monitor:
        return delay, None

    if region is not None:
        keys = ("left", "top", "width", "height")

        if not isinstance(region, dict):
            return delay, None

        if not all(
            type(region.get(k)) is int for k in keys
        ):
            return delay, None

        x, y, w, h = [region[k] for k in keys]
        if not (
            w > 0 and h > 0
            and monitor["left"] <= x
            and monitor["top"] <= y
            and x+w <= monitor["left"]+monitor["width"]
            and y+h <= monitor["top"]+monitor["height"]
        ):
            return delay, None

        region = {k: region[k] for k in keys}

    return delay, region


def observed_detect(frame):
    started = time.perf_counter()
    result = _original_detect(frame)
    app = _app

    if app is not None:
        with app.diag_lock:
            app.scan_ms = (
                time.perf_counter()-started
            ) * 1000
            app.matches = len(result)

        if (
            app.preview_enabled.is_set()
            and started >= app.next_preview
        ):
            app.next_preview = started + .2

            try:
                h, w = frame.shape[:2]
                scale = min(1, 720/w, 400/h)
                small = base.cv2.resize(
                    frame,
                    (
                        max(1, round(w*scale)),
                        max(1, round(h*scale)),
                    ),
                )

                for x, y, radius, score in result:
                    center = (
                        round(x*scale), round(y*scale)
                    )
                    base.cv2.circle(
                        small,
                        center,
                        max(2, round(radius*scale)),
                        (0, 255, 0),
                        2,
                    )
                    base.cv2.putText(
                        small,
                        f"PULL {score:.2f}",
                        center,
                        base.cv2.FONT_HERSHEY_SIMPLEX,
                        .45,
                        (0, 255, 0),
                        1,
                    )

                with app.diag_lock:
                    app.preview_frame = small

            except Exception as error:
                with app.diag_lock:
                    app.preview_error = str(error)

    return result


class SavedMenu(base.App):
    def __init__(self, root):
        global _app

        self.diag_lock = threading.Lock()
        self.preview_enabled = threading.Event()
        self.next_preview = 0
        self.preview_frame = None
        self.preview_error = ""
        self.scan_ms = 0
        self.matches = 0
        self.log = deque(maxlen=200)
        self.diag_window = None
        self.next_status = 0

        with base.CAPTURE() as capture:
            self.saved_monitor = dict(
                capture.monitors[1]
            )

        _app = self
        super().__init__(root)

        root.title("Fisch PULL — saved settings")
        box = self.start.master

        self.saved_message = tk.StringVar(
            value=(
                "Settings save automatically "
                "when stopping or closing."
            )
        )
        ttk.Label(
            box,
            textvariable=self.saved_message,
            wraplength=330,
        ).pack(anchor="w", pady=5)

        ttk.Button(
            box,
            text="Diagnostics",
            command=self.open_diagnostics,
        ).pack(fill="x", pady=4)

        ttk.Button(
            box,
            text="Save diagnostic report",
            command=self.save_report,
        ).pack(fill="x", pady=4)

        try:
            if SETTINGS.exists():
                data = json.loads(
                    SETTINGS.read_text(encoding="utf-8")
                )
                delay, region = valid_settings(
                    data, self.saved_monitor
                )
                self.delay_text.set(str(delay))

                with self.lock:
                    self.delay = delay/1000
                    self.region = region

                if region:
                    self.area.set(
                        f"Restored area: "
                        f"{region['width']} x "
                        f"{region['height']}"
                    )

                self.saved_message.set(
                    "Settings restored. "
                    "Automation starts stopped."
                )

        except Exception:
            self.saved_message.set(
                "Could not read saved settings; "
                "using defaults."
            )

    def save_settings(self):
        try:
            delay = int(self.delay_text.get())
            if not 0 <= delay <= 5000:
                return

            with self.lock:
                region = (
                    dict(self.region)
                    if self.region else None
                )

            data = {
                "delay_ms": delay,
                "region": region,
                "monitor": self.saved_monitor,
            }

            temporary = SETTINGS.with_suffix(
                ".json.tmp"
            )
            temporary.write_text(
                json.dumps(data, indent=2),
                encoding="utf-8",
            )
            temporary.replace(SETTINGS)
            self.saved_message.set("Settings saved.")

        except Exception as error:
            self.saved_message.set(
                "Settings not saved: " + str(error)
            )

    def toggle(self):
        super().toggle()
        self.save_settings()

    def stop(self):
        super().stop()
        self.save_settings()

    def reset(self):
        super().reset()
        self.save_settings()

    def select_finish(self):
        super().select_finish()
        self.save_settings()

    def close(self):
        self.preview_enabled.clear()
        super().close()

    def emit(self, kind, text=""):
        with self.diag_lock:
            self.log.append({
                "time": time.strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "event": kind,
                "detail": text,
            })
        super().emit(kind, text)

    def open_diagnostics(self):
        if (
            self.diag_window is not None
            and self.diag_window.winfo_exists()
        ):
            self.diag_window.lift()
            return

        win = tk.Toplevel(self.root)
        self.diag_window = win
        win.title(
            "Detector preview — return focus to Roblox"
        )
        win.attributes("-topmost", True)

        ttk.Label(
            win,
            text=(
                "Green circles show recognized buttons. "
                "Keep this window away from PULL."
            ),
        ).pack(padx=10, pady=6)

        self.preview_label = ttk.Label(
            win,
            text=(
                "Return to Roblox with F1 enabled "
                "to see the preview."
            ),
        )
        self.preview_label.pack(padx=10, pady=5)

        self.diag_text = tk.StringVar()
        ttk.Label(
            win,
            textvariable=self.diag_text,
            wraplength=700,
            justify="left",
        ).pack(anchor="w", padx=10, pady=8)

        def hide():
            self.preview_enabled.clear()
            win.destroy()
            self.diag_window = None

        win.protocol("WM_DELETE_WINDOW", hide)
        self.preview_enabled.set()

    def save_report(self):
        try:
            with self.diag_lock:
                data = {
                    "scan_ms": round(self.scan_ms, 2),
                    "recognized_buttons": self.matches,
                    "events": list(self.log),
                }

            REPORT.write_text(
                json.dumps(data, indent=2),
                encoding="utf-8",
            )
            messagebox.showinfo(
                "Report saved", str(REPORT)
            )

        except Exception as error:
            messagebox.showerror(
                "Report", str(error)
            )

    def poll(self):
        super().poll()

        if (
            self.quit.is_set()
            or time.perf_counter() < self.next_status
        ):
            return

        self.next_status = time.perf_counter() + .2

        with self.lock:
            running = self.running
            tracks = [dict(t) for t in self.tracks]

        now = time.perf_counter()
        visible = [
            t for t in tracks
            if now-t["seen"] < .09
        ]
        pending = [
            t for t in visible if not t["clicked"]
        ]

        if running:
            if not self.mouse.active():
                self.status.set(
                    "Paused: return focus to Roblox."
                )
            elif pending:
                remaining = max(
                    0,
                    min(t["due"] for t in pending)-now,
                )
                self.status.set(
                    "Tracking PULL — click due in "
                    f"{remaining*1000:.0f} ms"
                )
            elif visible:
                self.status.set(
                    "Button already clicked; "
                    "waiting for the next one."
                )
            else:
                self.status.set(
                    "Scanning for the matching "
                    "green PULL button."
                )

        if self.preview_enabled.is_set():
            with self.diag_lock:
                frame = self.preview_frame
                ms = self.scan_ms
                count = self.matches
                error = self.preview_error

            rows = [
                f"Detector: {ms:.1f} ms | "
                f"recognized: {count} | "
                f"clicks sent: {self.count}"
            ]

            for target in visible:
                if target["clicked"]:
                    state = "already clicked"
                else:
                    remaining = max(
                        0, target["due"]-now
                    ) * 1000
                    state = (
                        f"waiting {remaining:.0f} ms"
                    )

                rows.append(
                    f"({target['x']}, {target['y']})"
                    f" — {state}"
                )

            if error:
                rows.append(
                    "Preview error: " + error
                )

            self.diag_text.set("\n".join(rows))

            if frame is not None:
                try:
                    ok, encoded = base.cv2.imencode(
                        ".ppm", frame
                    )
                    if ok:
                        photo = tk.PhotoImage(
                            data=encoded.tobytes(),
                            format="PPM",
                        )
                        self.preview_label.configure(
                            image=photo, text=""
                        )
                        self.preview_label.image = photo

                except Exception as error:
                    self.diag_text.set(
                        "Preview unavailable: "
                        + str(error)
                    )


if __name__ == "__main__":
    try:
        base.detect = observed_detect
        base.App = SavedMenu
        base.main()

    except Exception:
        import traceback
        messagebox.showerror(
            "Fisch PULL",
            traceback.format_exc(),
        )