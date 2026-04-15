import json
import os
from config import logger

# Path to persistent memory
MEMORY_DIR = os.path.join(os.path.expanduser("~"), "Documents", "Talis")
MEMORY_FILE = os.path.join(MEMORY_DIR, "memory.json")

def load_memory():
    """Loads memory from JSON file or returns default structure."""
    if not os.path.exists(MEMORY_FILE):
        return {"contacts": {}, "shortcuts": {}}
    
    try:
        with open(MEMORY_FILE, "r") as f:
            memory = json.load(f)
            logger.info("Memory loaded successfully.")
            return memory
    except Exception as e:
        logger.error(f"Error loading memory: {e}")
        return {"contacts": {}, "shortcuts": {}}

def save_memory(memory):
    """Saves memory to JSON file."""
    try:
        if not os.path.exists(MEMORY_DIR):
            os.makedirs(MEMORY_DIR)
        
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f, indent=4)
        return True
    except Exception as e:
        logger.error(f"Error saving memory: {e}")
        return False

def remember_contact(name: str, value: str):
    """Stores a contact in memory."""
    memory = load_memory()
    memory["contacts"][name.lower().strip()] = value.strip()
    if save_memory(memory):
        logger.info(f"Contact saved: {name}")
        return True
    return False

def remember_shortcut(name: str, workflow: list):
    """Stores a shortcut workflow in memory."""
    memory = load_memory()
    memory["shortcuts"][name.lower().strip()] = workflow
    if save_memory(memory):
        logger.info(f"Shortcut saved: {name}")
        return True
    return False

def get_contact(name: str):
    """Retrieves a contact value."""
    memory = load_memory()
    return memory["contacts"].get(name.lower().strip())

def get_shortcut(name: str):
    """Retrieves a shortcut workflow."""
    memory = load_memory()
    return memory["shortcuts"].get(name.lower().strip())
