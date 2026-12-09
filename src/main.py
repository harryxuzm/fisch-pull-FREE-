import ctypes
import hashlib
import os
import sys
from tkinter import messagebox

from app_paths import DATA_DIR, migrate_legacy


def launch():
    if sys.platform != 'win32':
        raise RuntimeError('Fisch Pull runs on Windows.')
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    kernel.CreateMutexW.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel.CloseHandle.restype = ctypes.c_int
    identity = hashlib.sha256(os.environ.get('USERPROFILE', '').encode()).hexdigest()[:16]
    ctypes.set_last_error(0)
    handle = kernel.CreateMutexW(None, False, 'Local\\FischPullApp_'+identity)
    error = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(error)
    try:
        if error == 183:
            messagebox.showinfo('Fisch Pull', 'Fisch Pull is already running. Check Alt+Tab.')
            return
        migrate_legacy()
        import fisch_tracking as base
        import fisch_menu
        import fisch_recovery
        import fisch_auto
        from crystal_crasher import install
        from harpoon_presets import PresetSelection, add_preset_menu
        presets = PresetSelection(DATA_DIR / 'harpoon_preset.json')
        install(base, fisch_menu, presets.detector)
        from tracking_runtime import install as install_tracking
        install_tracking(base)
        from compact_ui import remove_diagnostics
        from release_ui import add_release_controls
        original_init = fisch_auto.AutoMenu.__init__
        def release_init(self, root):
            original_init(self, root)
            remove_diagnostics(self)
            add_preset_menu(self, presets)
            add_release_controls(self)
        fisch_auto.AutoMenu.__init__ = release_init
        base.Mouse.send = fisch_auto.timed_send
        base.detect = fisch_recovery.detect_with_snapshots
        base.App = fisch_auto.AutoMenu
        base.main()
    finally:
        kernel.CloseHandle(handle)


def self_test():
    # Dependency/GUI initialization only. Never starts the macro or injects input.
    import numpy
    import cv2
    import mss
    import tkinter
    import fisch_tracking
    import fisch_menu
    import fisch_recovery
    import fisch_auto
    from crystal_crasher import install
    from harpoon_presets import PresetSelection, add_preset_menu
    presets = PresetSelection(DATA_DIR / 'harpoon_preset.json')
    install(fisch_tracking, fisch_menu, presets.detector)
    from tracking_runtime import install as install_tracking
    install_tracking(fisch_tracking)
    root = tkinter.Tk()
    root.withdraw()
    from compact_ui import remove_diagnostics
    root.update_idletasks()
    root.destroy()


if __name__ == '__main__':
    try:
        if '--self-test' in sys.argv:
            self_test()
        else:
            launch()
    except Exception:
        import traceback
        detail = traceback.format_exc()
        (DATA_DIR / 'FischPull_error.txt').write_text(detail, encoding='utf-8')
        if '--self-test' in sys.argv:
            raise SystemExit(1)
        messagebox.showerror('Fisch Pull', detail)
