import tkinter as tk
from tkinter import ttk
from datetime import datetime

from .. import history_store as store
from ..themes import apply_theme, text_tags_config
from ..config import save_config
from ..bot_logic import BOT_NAME, DEFAULT_USER_NAME

class ChatScreen(tk.Frame):

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.bot = app.bot
        self.theme = app.theme

        header = ttk.Frame(self)
        header.pack(side=tk.TOP, fill="x", padx=12, pady=(12, 8))

        self.title_lbl = ttk.Label(header, text="Chat", font=("Segoe UI", 16, "bold"))
        self.title_lbl.pack(side=tk.LEFT)

        right = ttk.Frame(header)
        right.pack(side=tk.RIGHT)

        ttk.Label(right, text="User:").pack(side=tk.LEFT, padx=(0, 6))
        self.user_var = tk.StringVar(value=self.bot.user_name or DEFAULT_USER_NAME)
        self.user_entry = tk.Entry(right, textvariable=self.user_var, relief="flat")
        self.user_entry.pack(side=tk.LEFT)
        self.user_entry.bind("<Return>", self._apply_user_name)

        self.save_name_btn = tk.Button(right, text="Save", relief="flat",
                                       command=self._apply_user_name, cursor="hand2")
        self.save_name_btn.pack(side=tk.LEFT, padx=(6, 0))

        self.text = tk.Text(
            self, state="disabled", wrap="word", height=20,
            relief="flat", bd=1, highlightthickness=1
        )
        self.text.pack(fill="both", expand=True, padx=12, pady=8)
        text_tags_config(self.text, self.theme)

        bottom = ttk.Frame(self)
        bottom.pack(side=tk.BOTTOM, fill="x", padx=12, pady=(8, 12))

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(bottom, textvariable=self.entry_var, relief="flat")
        self.entry.pack(side=tk.LEFT, fill="x", expand=True)
        self.entry.bind("<Return>", self._on_send_enter)
        self.entry.configure(insertwidth=2)

        self.send_btn = tk.Button(bottom, text="Send", relief="flat",
                                  command=self.send, cursor="hand2")
        self.send_btn.pack(side=tk.LEFT, padx=8)

        apply_theme(
            self.app, self.app.theme,
            widgets={
                "root_frames": [self, header, right, bottom],
                "labels": [self.title_lbl],
                "text": self.text,
                "entry": self.entry,
                "send_btn": self.send_btn,
                "menu": None,
            }
        )
        apply_theme(self.app, self.app.theme,
                    widgets={"entry": self.user_entry, "root_frames": [], "labels": []})

        self.entry.focus_set()

    def on_show(self):
        self.theme = self.app.theme
        text_tags_config(self.text, self.theme)
        self.refresh_history()
        if self.user_var.get() != (self.bot.user_name or DEFAULT_USER_NAME):
            self.user_var.set(self.bot.user_name or DEFAULT_USER_NAME)
        self.on_theme_changed()

    def on_theme_changed(self):
        self.theme = self.app.theme
        text_tags_config(self.text, self.theme)
        apply_theme(
            self.app, self.app.theme,
            widgets={
                "root_frames": [self],
                "labels": [self.title_lbl],
                "text": self.text,
                "entry": self.entry,
                "send_btn": self.send_btn,
                "menu": None,
            }
        )
        apply_theme(self.app, self.app.theme, widgets={"entry": self.user_entry})

    def _apply_user_name(self, _evt=None):
        new_name = (self.user_var.get() or "").strip() or DEFAULT_USER_NAME
        if new_name != self.bot.user_name:
            self.bot.set_user_name(new_name)
            self.app.cfg["user_name"] = new_name
            save_config(self.app.cfg)
            store.append("bot", f"Okay, I'll call you {new_name}.")

    def _on_send_enter(self, _evt):
        self.send()

    def send(self):
        user_text = (self.entry_var.get() or "").strip()
        if not user_text:
            return
        store.append("user", user_text)
        reply = self.app.bot.get_response(user_text)
        store.append("bot", reply)
        self.entry_var.set("")
        self.refresh_history()

    def refresh_history(self):
        msgs = store.read_all()
        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)

        user_name = self.bot.user_name or DEFAULT_USER_NAME
        bot_name = BOT_NAME

        for m in msgs:
            ts = m.get("ts") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            role = (m.get("role") or "").lower()
            body = m.get("text") or ""
            if role == "user":
                self._append_user_line(ts, user_name, body)
            elif role == "bot":
                self._append_bot_line(ts, bot_name, body)
            else:
                self.text.insert(tk.END, f"{ts} [{role}]: {body}\n")

        self.text.see(tk.END)
        self.text.config(state="disabled")

    def _append_user_line(self, ts: str, name: str, text: str):
        self.text.insert(tk.END, f"{ts} ", ("timestamp",))
        self.text.insert(tk.END, f"{name}: ", ("user_name",))
        self.text.insert(tk.END, text + "\n", ("user",))

    def _append_bot_line(self, ts: str, name: str, text: str):
        self.text.insert(tk.END, f"{ts} ", ("timestamp",))
        self.text.insert(tk.END, f"{name}: ", ("bot_name",))
        self.text.insert(tk.END, text + "\n", ("bot",))
