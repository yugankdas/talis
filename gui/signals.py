import queue
from PySide6.QtCore import QObject, Signal

class TalisSignals(QObject):
    # Queue for GUI-injected text commands
    command_queue = queue.Queue()
    
    # State signals: "idle", "listening", "thinking", "executing", "speaking", "error"
    state_changed = Signal(str)
    
    # Text signals
    transcript_received = Signal(str) # What the user said
    amplitude_received = Signal(float) # Voice volume (0.0 to 1.0)
    feedback_received = Signal(str)   # What Talis says back
    
    # Action signals
    action_started = Signal(str)      # "Opening Notepad"
    action_completed = Signal(str, bool) # Action target, success
    
    # UI signals
    toggle_main_window = Signal()
    exit_requested = Signal()
    stop_speech_requested = Signal()

# Global singleton
talis_signals = TalisSignals()
