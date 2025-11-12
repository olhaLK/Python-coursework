import tkinter as tk
from tkinter import ttk

HELP_TEXT = (
    "Tkinter ChatBot — educational prototype (English UI)\n\n"
    "Screens:\n"
    "• Chat — conversation with the rule-based bot.\n"
    "• Settings — Light/Dark theme switch (persisted in config.json).\n"
    "• History — view and export chat history (JSON/CSV).\n\n"
    "Hotkeys:\n"
    "• Enter — send a message in Chat.\n"
)

class HelpAboutScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text="Help / About", font=("Segoe UI", 14, "bold")).pack(
            anchor="w", padx=10, pady=(10, 6)
        )
        self.txt = tk.Text(self, wrap="word", height=25, relief="flat", bd=0, highlightthickness=0)
        self.txt.pack(fill="both", expand=True, padx=10, pady=6)
        self.txt.insert("1.0", HELP_TEXT)
        self.txt.config(state="disabled")

    def on_theme_changed(self):
        from ..themes import apply_theme
        apply_theme(self.app, self.app.theme, widgets={"root_frames": [self], "text": self.txt})
