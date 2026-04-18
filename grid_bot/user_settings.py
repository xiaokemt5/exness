import json
import os

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), "user_settings.json")

DEFAULTS = {
    "license_key": "",
    "mt5_login": "",
    "mt5_password": "",
    "mt5_server": "",
    "grid_step_pips": 10,
    "lot_size": 0.01,
    "grid_count": 5,
    "max_drawdown_usd": 50.0,
}


def load() -> dict:
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            return {**DEFAULTS, **data}
        except Exception:
            pass
    return dict(DEFAULTS)


def save(data: dict):
    merged = {**DEFAULTS, **data}
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
