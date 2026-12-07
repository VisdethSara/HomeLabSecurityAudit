from pathlib import Path
import json

CONFIG_DIR = Path(__file__).resolve().parent
PREF_JSON = CONFIG_DIR / "prefs.json" 

DEFAULT_PREFS = {
    "Service": {
        "enabled": "false",
        "local": "true"
    },
    "Proxmox": {
        "url": "https://proxmox.example.com",
        "user": "root@pam",
        "token_name": "your_token_name",
        "api_key": "your_api_key",
        "verify_ssl": True
    }
}


def load_config():
    if not PREF_JSON.exists():
        save_config(DEFAULT_PREFS)

    try:
        with PREF_JSON.open("r", encoding="utf-8") as file:
            prefs = json.load(file)
    except json.JSONDecodeError:
        print("Error: Invalid JSON in config file.")
        return DEFAULT_PREFS

    return prefs


def save_config(new_prefs: dict):
    try:
        with open(PREF_JSON, "w", encoding="utf-8") as file:
            json.dump(new_prefs, file, indent=4)
    except Exception as e:
        print(f"Error: Failed to save config: {e}")
        
prefs = load_config()
save_config(prefs)  # Save the loaded preferences back to the file to ensure defaults are written if missing