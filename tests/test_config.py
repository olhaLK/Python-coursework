import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'chatbot')))
from chatbot.config import load_config, save_config, DEFAULT_CONFIG


def test_default_when_no_file(tmp_path, monkeypatch):
    cfg_path = tmp_path / "config.json"
    monkeypatch.setenv("CHATBOT_CONFIG_PATH", str(cfg_path))
    cfg = load_config()
    assert cfg["user_name"] == DEFAULT_CONFIG["user_name"]
    assert cfg["theme"] == DEFAULT_CONFIG["theme"]

def test_save_then_load_roundtrip(tmp_path, monkeypatch):
    cfg_path = tmp_path / "config.json"
    monkeypatch.setenv("CHATBOT_CONFIG_PATH", str(cfg_path))

    save_config({"user_name": "Alice", "theme": "dark"})
    loaded = load_config()
    assert loaded["user_name"] == "Alice"
    assert loaded["theme"] == "dark"

def test_broken_file_falls_back(tmp_path, monkeypatch):
    cfg_path = tmp_path / "config.json"
    monkeypatch.setenv("CHATBOT_CONFIG_PATH", str(cfg_path))
    cfg_path.write_text("{bad json", encoding="utf-8")  # corrupt

    loaded = load_config()
    assert loaded["user_name"] == DEFAULT_CONFIG["user_name"]
    assert loaded["theme"] == DEFAULT_CONFIG["theme"]

def test_normalization(tmp_path, monkeypatch):
    cfg_path = tmp_path / "config.json"
    monkeypatch.setenv("CHATBOT_CONFIG_PATH", str(cfg_path))

    save_config({"user_name": "   ", "theme": "purple"})
    loaded = load_config()
    assert loaded["user_name"] == DEFAULT_CONFIG["user_name"]
    assert loaded["theme"] == "light"
