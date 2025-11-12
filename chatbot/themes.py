from dataclasses import dataclass
from tkinter import ttk

@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    fg: str
    entry_bg: str
    entry_fg: str
    text_bg: str
    text_fg: str
    accent: str
    border: str
    muted: str

THEME_LIGHT = Theme(
    name="light",
    bg="#FFFFFF",
    fg="#111111",
    entry_bg="#FFFFFF",
    entry_fg="#111111",
    text_bg="#FFFFFF",
    text_fg="#111111",
    accent="#0d6efd",
    border="#d0d0d0",
    muted="#6c757d",
)

THEME_DARK = Theme(
    name="dark",
    bg="#1e1f22",
    fg="#e6e6e6",
    entry_bg="#2b2d31",
    entry_fg="#e6e6e6",
    text_bg="#2b2d31",
    text_fg="#e6e6e6",
    accent="#66b0ff",
    border="#3a3a3a",
    muted="#9aa0a6",
)

def inverse(theme: Theme) -> Theme:
    return THEME_DARK if theme.name == "light" else THEME_LIGHT

def _style_entry_like(widget, theme: Theme):
    try:
        widget.configure(
            relief="flat",
            bd=1,
            highlightthickness=1,
            highlightbackground=theme.border,
            highlightcolor=theme.accent,
            insertbackground=theme.entry_fg,
        )
    except Exception:
        pass

def apply_theme(root, theme: Theme, widgets: dict | None = None):

    widgets = widgets or {}

    root.configure(bg=theme.bg)

    for frame in widgets.get("root_frames", []):
        try:
            frame.configure(bg=theme.bg)
        except Exception:
            pass

    for lbl in widgets.get("labels", []):
        try:
            lbl.configure(bg=theme.bg, fg=theme.fg)
        except Exception:
            pass

    text = widgets.get("text")
    if text:
        text.configure(background=theme.text_bg, foreground=theme.text_fg)
        _style_entry_like(text, theme)

    entry = widgets.get("entry")
    if entry:
        entry.configure(background=theme.entry_bg, foreground=theme.entry_fg)
        _style_entry_like(entry, theme)

    btn = widgets.get("send_btn")
    if btn:
        try:
            btn.configure(
                bg=theme.bg, fg=theme.fg,
                activebackground=theme.entry_bg,
                activeforeground=theme.entry_fg,
                relief="flat", bd=1,
                highlightthickness=1,
                highlightbackground=theme.border,
                highlightcolor=theme.accent,
                cursor="hand2",
            )
        except Exception:
            pass

    menu = widgets.get("menu")
    if menu:
        try:
            menu.configure(bg=theme.bg, fg=theme.fg,
                           activebackground=theme.entry_bg,
                           activeforeground=theme.entry_fg)
        except Exception:
            pass

    style = ttk.Style(root)
    try:
        if style.theme_use() not in ("clam", "alt", "default"):
            style.theme_use("clam")
    except Exception:
        pass

    style.configure("TFrame", background=theme.bg)
    style.configure("TLabel", background=theme.bg, foreground=theme.fg)
    style.configure("TButton", background=theme.bg, foreground=theme.fg, bordercolor=theme.border)
    style.map("TButton",
              background=[("active", theme.entry_bg)],
              foreground=[("active", theme.entry_fg)])
    style.configure("TRadiobutton", background=theme.bg, foreground=theme.fg)
    style.configure("TEntry", fieldbackground=theme.entry_bg, foreground=theme.entry_fg)

    style.configure("Treeview",
                    background=theme.text_bg,
                    fieldbackground=theme.text_bg,
                    foreground=theme.text_fg,
                    bordercolor=theme.border)
    style.map("Treeview",
              background=[("selected", theme.accent)],
              foreground=[("selected", "#ffffff")])
    style.configure("Treeview.Heading",
                    background=theme.bg,
                    foreground=theme.fg)

def text_tags_config(text_widget, theme: Theme):
    text_widget.tag_config("timestamp", foreground=theme.muted, font=("Segoe UI", 8))
    text_widget.tag_config("user_name", foreground=theme.accent, font=("Segoe UI", 9, "bold"))
    text_widget.tag_config("user", foreground=theme.accent, spacing3=4, lmargin1=200, lmargin2=200)
    text_widget.tag_config("bot_name", foreground="#20c997", font=("Segoe UI", 9, "bold"))
    text_widget.tag_config("bot", foreground="#20c997", spacing3=6, rmargin=200)
