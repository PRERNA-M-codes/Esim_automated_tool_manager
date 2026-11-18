"""Read, validate, and save the Tool Manager configuration."""
import json
from pathlib import Path

DEFAULT_CONFIG = {
    "tools": {
        "python": {"command": "python", "expected_version": "", "path": ""},
        "git": {"command": "git", "expected_version": "", "path": ""},
        "ngspice": {"command": "ngspice", "expected_version": "", "path": ""},
        "kicad": {"command": "kicad-cli", "expected_version": "", "path": ""}
    }
}


class ConfigManager:
    def __init__(self, config_path):
        self.config_path = Path(config_path)

    def load(self):
        """Load settings; create a default file if it is missing or invalid."""
        if not self.config_path.exists():
            self.save(DEFAULT_CONFIG)
            return json.loads(json.dumps(DEFAULT_CONFIG))

        try:
            with self.config_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict) or not isinstance(data.get("tools"), dict):
                raise ValueError("Configuration must contain a tools object.")
            # Merge defaults so newly added tools/settings don't break old configs.
            merged = json.loads(json.dumps(DEFAULT_CONFIG))
            for name, settings in data["tools"].items():
                if name in merged["tools"] and isinstance(settings, dict):
                    merged["tools"][name].update(settings)
            return merged
        except (json.JSONDecodeError, OSError, ValueError):
            # Preserve the bad file for inspection rather than silently overwriting it.
            backup = self.config_path.with_suffix(".invalid.json")
            try:
                self.config_path.replace(backup)
            except OSError:
                pass
            self.save(DEFAULT_CONFIG)
            return json.loads(json.dumps(DEFAULT_CONFIG))

    def save(self, data):
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.config_path.with_suffix(".tmp")
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
            file.write("\n")
        temp_path.replace(self.config_path)
