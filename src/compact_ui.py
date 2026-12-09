"""Show Settings directly, without the Diagnostics page or notebook tab strip."""
from tkinter import ttk


def remove_diagnostics(app):
    if getattr(app, '_diagnostics_removed', False):
        return True
    pending=list(app.root.winfo_children())
    removed=False
    while pending:
        widget=pending.pop()
        if isinstance(widget,ttk.Notebook):
            pages={widget.tab(tab,'text'):tab for tab in widget.tabs()}
            if 'Settings' in pages and 'Diagnostics' in pages:
                page=widget.nametowidget(pages['Diagnostics'])
                widget.forget(page)
                page.destroy()
                style=ttk.Style(app.root)
                style.configure('Compact.TNotebook',tabmargins=0,padding=0,borderwidth=0)
                style.layout('Compact.TNotebook.Tab',[])
                widget.configure(style='Compact.TNotebook')
                widget.select(pages['Settings'])
                removed=True
        pending.extend(widget.winfo_children())
    if removed:
        app.root.geometry('360x650')
        app._diagnostics_removed=True
    return removed

