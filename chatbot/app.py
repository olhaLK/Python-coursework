import tkinter as tk
from tkinter import ttk

from .config import load_config, save_config
from .themes import THEME_LIGHT, THEME_DARK
from .bot_logic import SimpleRuleBot
from .screens import ChatScreen, SettingsScreen, HelpAboutScreen, HistoryScreen
from . import history_store as store

WELCOME_TEXT = (
    "Hi! I'm your ChatBot.\n"
    "Type 'help' to see the list of commands, or just say 'hello'."
)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tkinter ChatBot • Router UI")
        self.geometry("900x600")

        self.cfg = load_config()
        self.theme = THEME_DARK if self.cfg.get("theme", "light") == "dark" else THEME_LIGHT
        self.bot = SimpleRuleBot(user_name=self.cfg.get("user_name", "Me"))

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)

        nav = ttk.Frame(self)
        nav.pack(side="top", fill="x")
        for label, key in [("Chat", "Chat"), ("Settings", "Settings"),
                           ("Help/About", "HelpAbout"), ("History", "History")]:
            ttk.Button(nav, text=label, command=lambda k=key: self.show(k)).pack(side="left", padx=4, pady=4)

        self.frames = {}
        screens = [(ChatScreen, "Chat"), (SettingsScreen, "Settings"), (HelpAboutScreen, "HelpAbout")]
        if HistoryScreen is not None:
            screens.append((HistoryScreen, "History"))

        for Screen, name in screens:
            frame = Screen(container, self)  # parent, app
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        try:
            if not store.read_all():
                store.append("bot", WELCOME_TEXT)
        except Exception:
            pass

        self.apply_theme(self.theme.name)
        self.show("Chat")

    def show(self, name: str):
        frame = self.frames[name]
        frame.tkraise()
        if hasattr(frame, "on_show"):
            frame.on_show()

    def apply_theme(self, theme_name: str):
        self.theme = THEME_DARK if theme_name == "dark" else THEME_LIGHT
        self.configure(bg=self.theme.bg)
        self.cfg["theme"] = self.theme.name
        save_config(self.cfg)

        for frame in self.frames.values():
            if hasattr(frame, "on_theme_changed"):
                frame.on_theme_changed()

def main():
    App().mainloop()

if __name__ == "__main__":
    main()

