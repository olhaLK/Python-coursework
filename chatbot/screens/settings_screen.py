import tkinter as tk
from tkinter import ttk
from ..config import save_config

class SettingsScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        ttk.Label(self, text="Settings", font=("Segoe UI", 14, "bold")).pack(
            anchor="w", padx=10, pady=(10, 6)
        )
        ttk.Label(self, text="Theme:").pack(anchor="w", padx=10, pady=(6, 2))

        self.theme_var = tk.StringVar(value=self.app.theme.name)
        row = ttk.Frame(self); row.pack(anchor="w", padx=10, pady=4)

        ttk.Radiobutton(row, text="Light", variable=self.theme_var,
                        value="light", command=self._apply).pack(side="left")
        ttk.Radiobutton(row, text="Dark", variable=self.theme_var,
                        value="dark", command=self._apply).pack(side="left", padx=10)

        ttk.Label(
            self,
            text="Theme is saved in config.json and applied to all screens. "
                 "You can change your name on the Chat screen."
        ).pack(anchor="w", padx=10, pady=(10, 6))

    def _apply(self):
        self.app.apply_theme(self.theme_var.get())
        cfg = dict(self.app.cfg)
        cfg["theme"] = self.app.theme.name
        cfg["user_name"] = self.app.bot.user_name
        save_config(cfg)

    def on_theme_changed(self):
        from ..themes import apply_theme
        apply_theme(self.app, self.app.theme, widgets={"root_frames": [self]})
