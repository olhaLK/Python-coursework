import json
from datetime import datetime
from pathlib import Path
from .config import load_config

def _path() -> Path:
    cfg = load_config()
    raw = cfg.get("history_path")
    try:
        p = Path(raw) if raw else Path(__file__).with_name("history.txt")
    except Exception:
        p = Path(__file__).with_name("history.txt")
    return p

def append(role: str, text: str, ts: str | None = None):
    rec = {"ts": ts or datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "role": role, "text": text}
    p = _path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def read_all():
    p = _path()
    items = []
    if p.exists():
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    items.append(json.loads(line))
                except Exception:
                    pass
    return items
