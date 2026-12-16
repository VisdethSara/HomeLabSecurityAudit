import json
from pathlib import Path

import cryptography

CONFIG_DIR = Path(__file__).resolve().parent
PREF_JSON = CONFIG_DIR / "prefs.json"

DEFAULT_PREFS = {
    "Services": {
        "example_service": {
            "enabled": False,
            "type": "example",
            "connection_info": "Service-specific fields (see the example for your service)",
        },
        "Proxmox_1": {
            "enabled": False,
            "type": "proxmox",
            "url": "https://proxmox.example.com",
            "user": "root@pam",
            "token_name": "your_token_name",
            "api_key": "your_api_key",
            "verify_ssl": True,
        },
        "Unraid_1": {
            "enabled": False,
            "type": "unraid",
            "url": "https://unraid.example.com",
            "api_key": "your_api_key",
            "verify_ssl": True,
        },
        "NPM_1": {
            "enabled": False,
            "type": "npm",
            "url": "https://npm.example.com",
            "identity": "me@example.com",
            "secret": "your_secret",
            "verify_ssl": True,
        },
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
    temp_file = Path(f"{PREF_JSON}.tmp")
    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(new_prefs, file, indent=4)

        temp_file.replace(PREF_JSON)

    except (OSError, TypeError, ValueError) as e:
        temp_file.unlink(missing_ok=True)
        print(f"Error: Failed to save config: {e}")


def get_services(service_type=None):
    services = {
        name: service
        for name, service in prefs["Services"].items()
        if name != "example_service"
        and service["enabled"]
        and (service_type is None or service["type"] == service_type)
    }

    return services


prefs = load_config()
