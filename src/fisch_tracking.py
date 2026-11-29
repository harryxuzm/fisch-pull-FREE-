import base64
import ctypes
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

import cv2
import mss
import numpy as np


# Approximate fill color from your image.
# Tolerance allows small recording/compression differences.
GREEN_BGR = np.array([76, 104, 40], dtype=np.int16)
COLOR_TOLERANCE = 26

BITS = (
    "AAAAAAAAAAAAAAAAAAAAAPyCYMHEgmDBxoJgwcSCYMH4gmDB"
    "wMJgwcDGYMDAfH79ABgwwQAAAAAAAAAAAAAAAA=="
)
REFERENCE = np.unpackbits(
    np.frombuffer(base64.b64decode(BITS), np.uint8)
).reshape(16, 32)

CAPTURE = getattr(mss, "MSS", None) or mss.mss


def green_mask(frame):
    low = np.maximum(
        GREEN_BGR - COLOR_TOLERANCE, 0
    ).astype(np.uint8)
    high = np.minimum(
        GREEN_BGR + COLOR_TOLERANCE, 255
    ).astype(np.uint8)
    return cv2.inRange(frame, low, high)


def detect(frame):
    mask = green_mask(frame)
    results = []

    contours = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )[0]

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if min(w, h) < 24 or max(w, h) > 400:
            continue

        filled = np.zeros((h + 2, w + 2), np.uint8)
        cv2.drawContours(
            filled,
            [contour - (x - 1, y - 1)],
            -1, 255, -1,
        )
        distance = cv2.distanceTransform(
            filled, cv2.DIST_L2, 5
        )
        _, radius, _, point = cv2.minMaxLoc(distance)

        if radius < 12:
            continue
        if cv2.contourArea(contour) > 5 * radius * radius:
            continue

        cx = x + point[0] - 1
        cy = y + point[1] - 1
        score = 0.0

        for scale in (.80, .85, .90, .95, 1.0, 1.05):
            r = radius * scale
            patch = frame[
                max(0, round(cy-r*.36)):round(cy+r*.36),
                max(0, round(cx-r*.7)):round(cx+r*.7),
            ]
            if not patch.size:
                continue

            gray = cv2.cvtColor(
                cv2.resize(patch, (32, 16)),
                cv2.COLOR_BGR2GRAY,
            )
            ink = (
                gray < np.percentile(gray, 75) * .52
            ).astype(np.uint8)
            padded = np.pad(ink, 1)

            for dy in range(3):
                for dx in range(3):
                    sample = padded[dy:dy+16, dx:dx+32]
                    overlap = float(
                        (sample * REFERENCE).sum()
                    )
                    total = int(
                        sample.sum() + REFERENCE.sum()
                    )
                    score = max(
                        score, 2 * overlap / max(1, total)
                    )

        if score >= .68:
            results.append((cx, cy, radius, score))

    return sorted(
        results, key=lambda item: item[3], reverse=True
    )


class MouseData(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_int32),
        ("dy", ctypes.c_int32),
        ("data", ctypes.c_uint32),
        ("flags", ctypes.c_uint32),
        ("time", ctypes.c_uint32),
        ("extra", ctypes.c_size_t),
    ]


class InputUnion(ctypes.Union):
    _fields_ = [("mouse", MouseData)]


class Input(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32),
        ("data", InputUnion),
    ]


class Mouse:
    def __init__(self):
        self.api = ctypes.WinDLL(
            "user32", use_last_error=True
        )
        self.api.SendInput.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(Input),
            ctypes.c_int,
        ]
        self.api.SendInput.restype = ctypes.c_uint32
        self.api.GetForegroundWindow.restype = ctypes.c_void_p
        self.api.GetWindowTextW.argtypes = [
            ctypes.c_void_p,
            ctypes.c_wchar_p,
            ctypes.c_int,
        ]

    def send(self, flags, x=0, y=0):
        event = Input()
        event.data.mouse = MouseData(
            x, y, 0, flags, 0, 0
        )
        ctypes.set_last_error(0)

        sent = self.api.SendInput(
            1, ctypes.byref(event), ctypes.sizeof(event)
        )
        if sent != 1:
            raise RuntimeError(
                "Windows rejected input: "
                + str(ctypes.get_last_error())
            )

    def move(self, x, y):
        left, top, width, height = [
            self.api.GetSystemMetrics(i)
            for i in (76, 77, 78, 79)
        ]
        if (
            width < 2 or height < 2
            or not (
                left <= x < left + width
                and top <= y < top + height
            )
        ):
            raise RuntimeError(
                "Target is outside the desktop."
            )

        nx = round((x-left) * 65535 / (width-1))
        ny = round((y-top) * 65535 / (height-1))
        self.send(0xC001, nx, ny)

    def active(self):
        title = ctypes.create_unicode_buffer(512)
        self.api.GetWindowTextW(
            self.api.GetForegroundWindow(), title, 512
        )
        return "roblox" in title.value.lower()



def _safe_green_area(capture, mouse, target):
    half = max(18, round(target["r"] * 1.40))
    api = mouse.api

    vx, vy, vw, vh = [
        api.GetSystemMetrics(i)
        for i in (76, 77, 78, 79)
    ]

    left = max(vx, target["x"] - half)
    top = max(vy, target["y"] - half)
    right = min(vx + vw, target["x"] + half + 1)
    bottom = min(vy + vh, target["y"] + half + 1)

    if right <= left or bottom <= top:
        return None

    frame = np.array(capture.grab({
        "left": left,
        "top": top,
        "width": right - left,
        "height": bottom - top,
    }))[:, :, :3]

    # Require a fresh PULL match, not just green pixels.
    from fisch_menu import _original_detect

    matches = []

    for x, y, radius, score in _original_detect(frame):
        dx = left + x - target["x"]
        dy = top + y - target["y"]

        if (
            score >= .68
            and dx*dx + dy*dy
                <= max(15, target["r"] * .55)**2
            and target["r"] * .65
                <= radius <= target["r"] * 1.5
        ):
            matches.append((x, y, radius, score))

    if not matches:
        return None

    cx, cy, radius, score = max(
        matches, key=lambda item: item[3]
    )


    # CENTER_CLICK_V1
    mask = green_mask(frame)
    yy, xx = np.ogrid[
        :mask.shape[0], :mask.shape[1]
    ]
    inner = (
        (xx-cx)**2 + (yy-cy)**2
        <= max(6, round(radius*.22))**2
    )
    pixels = max(
        1, int(np.count_nonzero(inner))
    )
    green_fraction = (
        np.count_nonzero(mask[inner]) / pixels
    )

    hsv = cv2.cvtColor(
        frame, cv2.COLOR_BGR2HSV
    )
    gray = (
        (hsv[:, :, 1] < 45)
        & (hsv[:, :, 2] >= 25)
        & (hsv[:, :, 2] <= 190)
    )
    gray_fraction = (
        np.count_nonzero(gray & inner) / pixels
    )

    # Allow black PULL lettering, but not gray fill.
    center_ok = not bool(gray[cy, cx])

    if (
        green_fraction < .45
        or gray_fraction > .08
        or not center_ok
    ):
        return None

    allowed = np.zeros(
        mask.shape, np.float32
    )
    cv2.circle(
        allowed, (cx, cy), 3, 5, -1
    )
    return (
        (left+cx, top+cy),
        allowed,
        left,
        top,
    )


def _point_is_green(point, area):
    if point is None or area is None:
        return False

    distance, left, top = area[1:]
    x = point[0] - left
    y = point[1] - top

    return (
        0 <= y < distance.shape[0]
        and 0 <= x < distance.shape[1]
        and distance[y, x] >= 4
    )



# FISCH_HOVER_DELAY_V1
class _HoverPoint(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_int32),
        ("y", ctypes.c_int32),
    ]


def _hover_update(target, on_button, now, delay):
    duration = max(.025, delay)

    if not on_button:
        if target.get("_hover_since") is not None:
            target["_hover_resets"] = target.get("_hover_resets", 0) + 1
        target["_hover_since"] = None
        target["due"] = now + duration
        return False

    if target.get("_hover_since") is None:
        target["_hover_since"] = now

    target["due"] = (
        target["_hover_since"] + duration
    )
    return now >= target["due"]


class App:
    def __init__(self, root):
        self.root = root
        self.mouse = Mouse()
        self.lock = threading.RLock()
        self.quit = threading.Event()
        self.events = queue.Queue(maxsize=100)

        self.running = False
        self.selecting = False
        self.region = None
        self.delay = .200
        self.generation = 0
        self.tracks = []
        self.keys = {}
        self.count = 0
        self.last_pointer = None

        root.title("Fisch PULL — tracking")
        root.resizable(False, False)

        box = ttk.Frame(root, padding=18)
        box.pack()

        ttk.Label(
            box, text="Fisch PULL",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            box,
            text="Green fill + PULL lettering required",
        ).pack(anchor="w", pady=6)

        ttk.Label(
            box,
            text="Delay (ms; applied when starting)",
        ).pack(anchor="w")

        self.delay_text = tk.StringVar(value="200")
        ttk.Entry(
            box,
            textvariable=self.delay_text,
            width=10,
        ).pack(anchor="w", pady=5)

        self.start = ttk.Button(
            box, text="Start (F1)", command=self.toggle
        )
        self.start.pack(fill="x", pady=4)

        ttk.Button(
            box, text="Select area (F5)",
            command=self.select,
        ).pack(fill="x", pady=4)

        ttk.Button(
            box, text="Use whole primary screen",
            command=self.reset,
        ).pack(fill="x", pady=4)

        self.area = tk.StringVar(
            value="Whole primary screen"
        )
        ttk.Label(
            box, textvariable=self.area
        ).pack(anchor="w", pady=6)

        self.status = tk.StringVar(value="Stopped")
        ttk.Label(
            box, textvariable=self.status,
            wraplength=330,
        ).pack(anchor="w", pady=6)

        self.counter = ttk.Label(
            box, text="Clicks sent: 0"
        )
        self.counter.pack(anchor="w")

        ttk.Label(
            box,
            text=(
                "F1 start/stop | F5 area | Esc quit\n"
                "Start, then return to Roblox."
            ),
        ).pack(anchor="w", pady=8)

        root.protocol("WM_DELETE_WINDOW", self.close)

        threading.Thread(
            target=self.scan, daemon=True
        ).start()
        threading.Thread(
            target=self.click, daemon=True
        ).start()

        root.after(40, self.poll)

    def emit(self, kind, text=""):
        try:
            self.events.put_nowait((kind, text))
        except queue.Full:
            pass

    def stop(self):
        with self.lock:
            self.running = False
            self.generation += 1
            self.tracks.clear()
            self.last_pointer = None

        self.start.configure(text="Start (F1)")
        self.status.set("Stopped")

    def toggle(self):
        if self.selecting:
            return
        if self.running:
            self.stop()
            return

        try:
            delay = int(self.delay_text.get())
            if not 0 <= delay <= 5000:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Delay", "Enter 0–5000 milliseconds."
            )
            return

        with self.lock:
            self.delay = delay / 1000
            self.running = True
            self.generation += 1

        self.start.configure(text="Stop (F1)")
        self.status.set(
            "Running. Waiting for a matching green PULL button."
        )

    def reset(self):
        self.stop()
        with self.lock:
            self.region = None
        self.area.set("Whole primary screen")

    def select(self):
        if self.selecting:
            return

        self.stop()
        self.selecting = True
        self.root.withdraw()
        self.root.after(200, self.select_finish)

    def select_finish(self):
        try:
            with CAPTURE() as capture:
                monitor = dict(capture.monitors[1])
                frame = np.array(
                    capture.grab(monitor)
                )[:, :, :3].copy()

            selection = cv2.selectROI(
                "Drag area; Enter saves; C cancels",
                frame, True, False,
            )
            x, y, w, h = map(int, selection)

            if w and h:
                with self.lock:
                    self.region = {
                        "left": monitor["left"] + x,
                        "top": monitor["top"] + y,
                        "width": w,
                        "height": h,
                    }
                self.area.set(
                    f"Selected area: {w} x {h}"
                )

        except Exception as error:
            messagebox.showerror("Area", str(error))
        finally:
            cv2.destroyAllWindows()
            self.selecting = False
            self.root.deiconify()

    def scan(self):
        try:
            with CAPTURE() as capture:
                monitor = dict(capture.monitors[1])
                while not self.quit.is_set():
                    began = time.perf_counter()
                    with self.lock:
                        enabled = self.running
                        generation = self.generation
                        region = dict(self.region or monitor)
                    if not enabled or not self.mouse.active():
                        with self.lock:
                            self.tracks.clear()
                        self.quit.wait(0.025)
                        continue
                    captured = time.perf_counter()
                    frame = np.array(capture.grab(region))[:, :, :3]
                    detections = detect(frame)
                    now = time.perf_counter()
                    with self.lock:
                        if generation != self.generation or not self.running:
                            continue
                        self.tracks = [t for t in self.tracks if now - t['seen'] < 0.25]
                        used = set()
                        for x, y, radius, score in detections:
                            x += region['left']
                            y += region['top']
                            matches = [(i, (t['x'] - x) ** 2 + (t['y'] - y) ** 2) for i, t in enumerate(self.tracks) if i not in used]
                            match = min(matches, key=lambda item: item[1], default=None)
                            if match and match[1] < max(45, radius * 1.2) ** 2:
                                i = match[0]
                                self.tracks[i].update(x=x, y=y, r=radius, seen=now)
                            else:
                                self.tracks.append({'x': x, 'y': y, 'r': radius, 'seen': now, 'due': now + self.delay, 'clicked': False})
                                i = len(self.tracks) - 1
                            used.add(i)
                    elapsed = time.perf_counter() - began
                    self.quit.wait(max(0.002, 0.025 - elapsed))
        except Exception as error:
            self.emit('error', str(error))



    def click(self):
        try:
            api = self.mouse.api
            api.GetCursorPos.argtypes = [
                ctypes.POINTER(_HoverPoint)
            ]
            api.GetCursorPos.restype = ctypes.c_int

            def position():
                point = _HoverPoint()
                if not api.GetCursorPos(
                    ctypes.byref(point)
                ):
                    raise RuntimeError(
                        "Windows could not read "
                        "the cursor position."
                    )
                return point.x, point.y

            with CAPTURE() as capture:
                while not self.quit.is_set():
                    pressed = False
                    now = time.perf_counter()
                    active = self.mouse.active()

                    with self.lock:
                        pending = [
                            t for t in self.tracks
                            if not t["clicked"]
                            and now-t["seen"] < .09
                        ]

                        target = (
                            min(
                                pending,
                                key=lambda t: t["due"],
                                default=None,
                            )
                            if self.running and active
                            else None
                        )

                        for other in self.tracks:
                            if (
                                not other["clicked"]
                                and other is not target
                            ):
                                _hover_update(
                                    other, False,
                                    now, self.delay,
                                )

                        if target is not None:
                            area = _safe_green_area(
                                capture,
                                self.mouse,
                                target,
                            )

                            if area is None:
                                _hover_update(
                                    target,
                                    False,
                                    time.perf_counter(),
                                    self.delay,
                                )

                            else:
                                aim = area[0]
                                before = position()
                                tolerance = max(
                                    6, target["r"]*.20
                                )

                                stayed = (
                                    (before[0]-aim[0])**2
                                    + (before[1]-aim[1])**2
                                    <= tolerance**2
                                )

                                if not stayed:
                                    _hover_update(
                                        target,
                                        False,
                                        time.perf_counter(),
                                        self.delay,
                                    )

                                if before != aim:
                                    self.mouse.move(*aim)

                                self.last_pointer = aim
                                after = position()

                                centered = (
                                    (after[0]-aim[0])**2
                                    + (after[1]-aim[1])**2
                                    <= 3**2
                                )

                                now = time.perf_counter()
                                ready = _hover_update(
                                    target,
                                    centered,
                                    now,
                                    self.delay,
                                )

                                if (
                                    ready
                                    and now-target["seen"] < .09
                                    and self.mouse.active()
                                    and not self.quit.is_set()
                                ):
                                    target["_last_hover_ms"] = (time.perf_counter() - target["_hover_since"]) * 1000
                                    self.mouse.send(0x0002)
                                    target["clicked"] = True
                                    target["_hover_since"] = None
                                    pressed = True

                    if pressed:
                        try:
                            self.quit.wait(.050)
                        finally:
                            self.mouse.send(0x0004)

                        self.emit('click', f"hover_ms={target.get('_last_hover_ms', 0):.1f}; resets={target.get('_hover_resets', 0)}")

                    self.quit.wait(.005)

        except Exception as error:
            self.emit("error", str(error))



    def poll(self):
        if self.quit.is_set():
            return

        while True:
            try:
                kind, text = self.events.get_nowait()
            except queue.Empty:
                break

            if kind == "error":
                self.stop()
                self.start.configure(state="disabled")
                self.status.set(
                    "Input or capture error. Restart after resolving it."
                )
                messagebox.showerror("Fisch PULL", text)

            elif kind == "click":
                self.count += 1
                self.counter.configure(
                    text=f"Clicks sent: {self.count}"
                )

        actions = [
            (0x70, self.toggle),
            (0x74, self.select),
            (0x1B, self.close),
        ]

        for key, action in actions:
            down = bool(
                self.mouse.api.GetAsyncKeyState(key)
                & 0x8000
            )
            previous = self.keys.get(key, False)
            self.keys[key] = down

            if down and not previous and not self.selecting:
                action()
                if self.quit.is_set():
                    return

        self.root.after(40, self.poll)

    def close(self):
        self.stop()
        self.quit.set()
        self.root.destroy()


def main():
    if sys.platform != "win32":
        raise SystemExit("Windows only.")

    cv2.setNumThreads(1)

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        ctypes.windll.user32.SetProcessDPIAware()

    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        messagebox.showerror(
            "Fisch PULL", traceback.format_exc()
        )
_STABLE_HOVER_V1 = True
