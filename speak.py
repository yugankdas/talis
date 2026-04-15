import subprocess
import threading

_current_speech_proc = None
_speech_lock = threading.Lock()

def speak(text):
    global _current_speech_proc
    print("Talis:", text)
    
    # Notify GUI that Talis is now speaking
    try:
        from gui.signals import talis_signals
        talis_signals.state_changed.emit("speaking")
        talis_signals.feedback_received.emit(text)
    except ImportError:
        pass

    spoken_text = text.replace("Talis", "Taeliss")
    spoken_text = spoken_text.replace("Yugank", "Yugaank")

    # Escape double quotes for PowerShell
    spoken_text = spoken_text.replace('"', "'")

    ps_command = (
        "Add-Type -AssemblyName System.Speech;"
        "$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        f'$voice.Speak("{spoken_text}")'
    )

    with _speech_lock:
        # Kill any previous speech first
        if _current_speech_proc and _current_speech_proc.poll() is None:
            _current_speech_proc.terminate()
            
        _current_speech_proc = subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", ps_command]
        )
    
    _current_speech_proc.wait()

def stop_speaking():
    """Immediately terminates the current TTS process."""
    global _current_speech_proc
    with _speech_lock:
        if _current_speech_proc and _current_speech_proc.poll() is None:
            _current_speech_proc.terminate()
            _current_speech_proc = None