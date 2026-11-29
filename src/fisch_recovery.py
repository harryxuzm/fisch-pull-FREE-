from app_paths import DATA_DIR
import json
import queue
import threading
import time
from pathlib import Path
from tkinter import ttk, messagebox

import fisch_menu as menu


base = menu.base
SNAPSHOTS = DATA_DIR / 'fisch_snapshots'
_previous_detect = menu.observed_detect
_recovery_app = None


def detect_with_snapshots(frame):
    result = _previous_detect(frame)
    app = _recovery_app

    if app is not None:
        with app.snapshot_lock:
            request = app.pending_snapshot
            app.pending_snapshot = None

        if request is not None:
            request["recognized_buttons"] = result

            try:
                app.snapshot_jobs.put_nowait(
                    (frame.copy(), request)
                )
            except queue.Full:
                app.notices.put(
                    "Snapshot queue busy; try F7 again."
                )

    return result


class RecoveryMenu(menu.SavedMenu):
    def __init__(self, root):
        global _recovery_app

        self.snapshot_lock = threading.Lock()
        self.pending_snapshot = None
        self.snapshot_jobs = queue.Queue(maxsize=2)
        self.notices = queue.Queue()
        self.recovery_keys = {}
        self.stalled = set()
        self.last_auto_snapshot = 0

        super().__init__(root)
        _recovery_app = self

        root.title("Fisch PULL — recovery tools")
        box = self.start.master

        ttk.Button(
            box,
            text="Rescan current button (F6)",
            command=self.rescan,
        ).pack(fill="x", pady=4)

        ttk.Button(
            box,
            text="Save snapshot (F7)",
            command=self.manual_snapshot,
        ).pack(fill="x", pady=4)

        self.recovery_text = menu.tk.StringVar(
            value=(
                "F6 rescans once. "
                "F7 saves evidence without clicking."
            )
        )
        ttk.Label(
            box,
            textvariable=self.recovery_text,
            wraplength=330,
        ).pack(anchor="w", pady=6)

        threading.Thread(
            target=self.write_snapshots,
            daemon=True,
        ).start()

    def request_snapshot(self, reason):
        with self.lock:
            metadata = {
                "reason": reason,
                "time": time.strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "delay_ms": round(self.delay * 1000),
                "region": (
                    dict(self.region)
                    if self.region else None
                ),
                "tracks": [
                    dict(t) for t in self.tracks
                ],
                "captured_after_request": True,
            }

        with self.snapshot_lock:
            self.pending_snapshot = metadata

    def rescan(self):
        if not self.running or self.selecting:
            self.recovery_text.set(
                "Start F1 and return to Roblox, "
                "then press F6."
            )
            return

        self.request_snapshot(
            "manual rescan: track state before reset"
        )

        with self.lock:
            self.generation += 1
            self.tracks.clear()
            self.last_pointer = None

        self.stalled.clear()
        self.recovery_text.set(
            "Rescanning. A recognized button can receive "
            "one new click after your normal delay."
        )

    def manual_snapshot(self):
        if not self.running:
            self.recovery_text.set(
                "Start F1 and return to Roblox, "
                "then press F7."
            )
            return

        self.request_snapshot(
            "manual snapshot; no rescan or extra click requested"
        )
        self.recovery_text.set(
            "Snapshot requested for the next scan."
        )

    def write_snapshots(self):
        while not self.quit.is_set():
            try:
                frame, metadata = (
                    self.snapshot_jobs.get(timeout=.2)
                )
            except queue.Empty:
                continue

            try:
                SNAPSHOTS.mkdir(exist_ok=True)
                stem = SNAPSHOTS / (
                    "pull_" + str(time.time_ns())
                )
                image = stem.with_suffix(".png")
                report = stem.with_suffix(".json")

                if not base.cv2.imwrite(
                    str(image), frame
                ):
                    raise RuntimeError(
                        "Could not write snapshot image."
                    )

                report.write_text(
                    json.dumps(
                        metadata,
                        indent=2,
                        default=str,
                    ),
                    encoding="utf-8",
                )

                old = sorted(
                    SNAPSHOTS.glob("pull_*.json"),
                    key=lambda p: p.name,
                )

                for stale in old[:-10]:
                    stale.with_suffix(".png").unlink(
                        missing_ok=True
                    )
                    stale.unlink(missing_ok=True)

                self.notices.put(
                    "Saved: " + image.name
                    + " (fisch_snapshots folder)"
                )

            except Exception as error:
                self.notices.put(
                    "Snapshot error: " + str(error)
                )

    def stop(self):
        super().stop()

        with self.snapshot_lock:
            self.pending_snapshot = None

        self.stalled.clear()

    def poll(self):
        super().poll()

        if self.quit.is_set():
            return

        actions = [
            (0x75, self.rescan),
            (0x76, self.manual_snapshot),
        ]

        for key, action in actions:
            down = bool(
                self.mouse.api.GetAsyncKeyState(key)
                & 0x8000
            )
            previous = self.recovery_keys.get(
                key, False
            )
            self.recovery_keys[key] = down

            if (
                down and not previous
                and not self.selecting
            ):
                action()

        while True:
            try:
                notice = self.notices.get_nowait()
                self.recovery_text.set(notice)
            except queue.Empty:
                break

        now = time.perf_counter()

        with self.lock:
            current_ids = {
                id(t) for t in self.tracks
            }
            unresolved = [
                id(t) for t in self.tracks
                if now - t["seen"] < .09
                and now > t["due"] + .8
            ]

        self.stalled.intersection_update(
            current_ids
        )
        fresh = [
            identity for identity in unresolved
            if identity not in self.stalled
        ]

        if (
            self.running
            and fresh
            and now - self.last_auto_snapshot >= 5
        ):
            self.stalled.update(fresh)
            self.last_auto_snapshot = now

            self.request_snapshot(
                "recognized button remained visible "
                "beyond its click deadline; "
                "no automatic retry"
            )


if __name__ == "__main__":
    try:
        base.detect = detect_with_snapshots
        base.App = RecoveryMenu
        base.main()

    except Exception:
        import traceback
        messagebox.showerror(
            "Fisch PULL",
            traceback.format_exc(),
        )