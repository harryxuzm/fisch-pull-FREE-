import queue
import threading
from tkinter import ttk, messagebox
import webbrowser

from app_version import VERSION
from release_updates import configured_repository, check_latest


def add_release_controls(app):
    box = app.start.master
    while box.master is not app.root:
        box = box.master
    footer = ttk.Frame(box)
    footer.pack(fill='x', pady=(5,0))
    ttk.Label(footer, text='Fisch Pull '+VERSION).pack(side='left')
    ttk.Label(box, text='Harpoon presets: Halibut / Crystal Crasher').pack(anchor='w')
    results = queue.Queue(maxsize=1)
    button = ttk.Button(footer, text='Check for updates')
    button.pack(side='right')

    def finish():
        if app.quit.is_set():
            return
        try:
            success, result = results.get_nowait()
        except queue.Empty:
            app.root.after(100, finish)
            return
        button.configure(state='normal', text='Check for updates')
        if not success:
            messagebox.showinfo('Update check', result, parent=app.root)
        elif result['newer']:
            if messagebox.askyesno('Update available',
                    f"Fisch Pull {result['version']} is available.\n\nOpen the official download page?\nClose this version before installing the update.", parent=app.root):
                webbrowser.open(result['url'])
        else:
            messagebox.showinfo('Fisch Pull', f'You are using the latest release ({VERSION}).', parent=app.root)

    def begin():
        repository = configured_repository()
        if repository is None:
            messagebox.showinfo('Update hosting',
                'Release hosting has not been configured by the publisher yet. This app still works offline.', parent=app.root)
            return
        app.stop()
        button.configure(state='disabled', text='Checking…')
        def worker():
            try:
                results.put((True, check_latest(repository, VERSION)))
            except Exception:
                results.put((False, 'Could not check for updates. Check your connection or try again later.'))
        threading.Thread(target=worker, daemon=True).start()
        app.root.after(100, finish)
    button.configure(command=begin)
