"""Safe JSON storage and persistent settings."""
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DEFAULTS = {"name": "Player", "sound": True, "music": True, "volume": 0.6,
            "timer": False, "difficulty": "Medium", "category": "Random"}


def load(filename, default):
    """Return saved JSON, or the default if missing, corrupt or the wrong type."""
    try:
        with open(os.path.join(DATA, filename), encoding="utf-8") as f:
            value = json.load(f)
        return value if isinstance(value, type(default)) else default
    except (OSError, ValueError):
        return default


def save(filename, value):
    try:
        os.makedirs(DATA, exist_ok=True)
        with open(os.path.join(DATA, filename), "w", encoding="utf-8") as f:
            json.dump(value, f, indent=2)
    except OSError as error:
        print("Could not save:", error)


def load_settings():
    saved = load("settings.json", {})
    result = {k: saved[k] if type(saved.get(k)) is type(v) else v for k, v in DEFAULTS.items()}
    if result["difficulty"] not in ("Easy", "Medium", "Hard"):
        result["difficulty"] = "Medium"
    result["volume"] = min(1.0, max(0.0, result["volume"]))
    return result
