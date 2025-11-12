import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from .. import history_store as store
from ..utils.exporter import export_to_json, export_to_csv

class HistoryScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        ttk.Label(self, text="History", font=("Segoe UI", 14, "bold")).pack(
            anchor="w", padx=10, pady=(10, 6)
        )

        cols = ("ts", "role", "text")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=18)
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=200 if c != "text" else 500, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=6)

        btns = ttk.Frame(self); btns.pack(anchor="e", padx=10, pady=(0, 10))
        ttk.Button(btns, text="Export JSON", command=self._exp_json).pack(side="left", padx=5)
        ttk.Button(btns, text="Export CSV",  command=self._exp_csv).pack(side="left", padx=5)

    def on_show(self):
        self._reload()

    def on_theme_changed(self):
        from ..themes import apply_theme
        apply_theme(self.app, self.app.theme, widgets={"root_frames": [self]})

    def _reload(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for m in store.read_all():
            self.tree.insert("", "end", values=(m.get("ts",""), m.get("role",""), m.get("text","")))

    def _exp_json(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not path: return
        export_to_json(store.read_all(), path)
        messagebox.showinfo("Export", "History exported to JSON")

    def _exp_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path: return
        export_to_csv(store.read_all(), path)
        messagebox.showinfo("Export", "History exported to CSV")
