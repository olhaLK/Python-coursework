import json
import os
from pathlib import Path
from typing import Dict, Any

DEFAULT_CONFIG: Dict[str, Any] = {
    "user_name": "Me",
    "theme": "light",
}

def _config_path() -> Path:
    env_path = os.getenv("CHATBOT_CONFIG_PATH")
    if env_path:
        try:
            return Path(env_path)
        except Exception:
            pass
    return Path(__file__).with_name("config.json")


def _normalize(data: Dict[str, Any]) -> Dict[str, Any]:
    theme = data.get("theme", "light")
    if theme not in ("light", "dark"):
        theme = "light"
    user_name = data.get("user_name", "Me").strip()
    if not user_name:
        user_name = "Me"
    out = dict(DEFAULT_CONFIG)
    out.update(data)
    out["theme"] = theme
    out["user_name"] = user_name
    return out

def load_config() -> Dict[str, Any]:
    path = _config_path()
    if not path.exists():
        return dict(DEFAULT_CONFIG)
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return _normalize(data)
    except Exception:
        return dict(DEFAULT_CONFIG)

def save_config(cfg: Dict[str, Any]) -> None:
    path = _config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(_normalize(cfg), f, ensure_ascii=False, indent=2)
    except Exception:
        pass
