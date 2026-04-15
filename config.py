import os
import logging
from datetime import datetime

# Get user home directory for portability
HOME = os.path.expanduser("~")

# Paths
TALIS_DIR = os.path.join(HOME, "Documents", "Talis")
REMINDERS_FILE = os.path.join(TALIS_DIR, "reminders.json")
NOTES_FILE = os.path.join(TALIS_DIR, "notes.txt")
SCREENSHOT_FOLDER = os.path.join(HOME, "Pictures", "Screenshots")

# Ensure directories exist
os.makedirs(TALIS_DIR, exist_ok=True)
os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)

# Logging Setup
LOG_FILE = os.path.join(TALIS_DIR, "talis.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("Talis")

# API Keys
# We now load this dynamically from settings.json via settings_manager
import settings_manager
GROQ_API_KEY = settings_manager.get_setting("groq_api_key")

# Assistant Identity
TALIS_PERSONA = "Talis: A highly sophisticated, advanced desktop assistant created by Yugank Das. Pronounce 'Yugank' as 'Yugaank' (long 'aa' sound, as in 'Das' or 'ARbitrary'). It has a professional, polite tone, ensures maximum efficiency, and strictly follows the instructions of its creator, Yugank. Never refers to itself as Jarvis."

def get_session_context():
    """Returns dynamic context for the LLM prompts."""
    now = datetime.now()
    return {
        "time": now.strftime("%I:%M %p"),
        "date": now.strftime("%A, %B %d, %Y"),
        "user": "Yugank"
    }

# Collections
FOLDERS = {
    "downloads": os.path.join(HOME, "Downloads"),
    "documents": os.path.join(HOME, "Documents"),
    "desktop": os.path.join(HOME, "Desktop"),
    "pictures": os.path.join(HOME, "Pictures"),
    "videos": os.path.join(HOME, "Videos"),
    "music": os.path.join(HOME, "Music")
}

WEBSITES = {
    "gmail": "https://mail.google.com",
    "youtube": "https://www.youtube.com",
    "github": "https://github.com",
    "chat gpt": "https://chat.openai.com",
    "reddit": "https://www.reddit.com",
    "linkedin": "https://www.linkedin.com",
    "netflix": "https://www.netflix.com",
    "spotify": "https://open.spotify.com",
    "claude": "https://claude.ai/",
    "meet": "https://meet.google.com",
    "whatsapp": "https://web.whatsapp.com/",
    "road map": "https://roadmap.sh"
}

APPS = {
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "browser": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "antigravity": os.path.join(HOME, r"AppData\Local\Programs\antigravity\Antigravity.exe"),
    "powershell": "powershell",
    "notepad": "notepad",
    "calculator": "calc",
    "paint": "mspaint",
    "command prompt": "cmd",
    "task manager": "taskmgr"
}

PROCESSES = {
    "edge": "msedge.exe",
    "antigravity": "Antigravity.exe",
    "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe",
    "paint": "mspaint.exe",
    "powershell": "powershell.exe",
    "command prompt": "cmd.exe"
}
