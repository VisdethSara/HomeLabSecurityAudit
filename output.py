import json
from pathlib import Path


def save_file(new_prefs: dict, save_file: str):
    temp_file = Path(f"{save_file}.tmp")

    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(new_prefs, file, indent=4)

        temp_file.replace(save_file)

    except (OSError, TypeError, ValueError) as e:
        temp_file.unlink(missing_ok=True)
        print(f"Error: Failed to save output: {e}")
