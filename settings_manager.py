import json
import os
from datetime import datetime

# Paths
HOME = os.path.expanduser("~")
TALIS_DIR = os.path.join(HOME, "Documents", "Talis")
SETTINGS_FILE = os.path.join(TALIS_DIR, "settings.json")

DEFAULT_SETTINGS = {
    "groq_api_key": "YOUR_GROQ_API_KEY_HERE",
    "model": "llama-3.3-70b-versatile",
    "temperature": 0.2
}

def load_settings():
    """Load settings from JSON file or return defaults."""
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS.copy()
    
    try:
        with open(SETTINGS_FILE, "r") as f:
            settings = json.load(f)
            # Ensure all default keys exist
            for key, val in DEFAULT_SETTINGS.items():
                if key not in settings:
                    settings[key] = val
            return settings
    except Exception as e:
        print(f"Error loading settings: {e}")
        return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    """Save settings to JSON file."""
    try:
        os.makedirs(TALIS_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w") as f:
            json.dump(settings, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving settings: {e}")
        return False

def get_setting(key):
    """Get a specific setting value."""
    settings = load_settings()
    return settings.get(key, DEFAULT_SETTINGS.get(key))

def update_setting(key, value):
    """Update and save a specific setting."""
    settings = load_settings()
    settings[key] = value
    return save_settings(settings)
