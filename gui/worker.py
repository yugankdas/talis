import time
from PySide6.QtCore import QThread, Signal
from listen import listen
from processor import process_command
from speak import speak
from gui.signals import talis_signals
from config import logger

class TalisWorker(QThread):
    def __init__(self):
        super().__init__()
        self._running = True

    def run(self):
        logger.info("Talis GUI Worker started.")
        talis_signals.state_changed.emit("idle")
        
        while self._running:
            try:
                # 1. Listening phase
                # We pass lambdas to update state and amplitude signals
                command = listen(
                    status_callback=lambda s: talis_signals.state_changed.emit(s),
                    amplitude_callback=lambda a: talis_signals.amplitude_received.emit(a)
                )
                
                if not command:
                    talis_signals.state_changed.emit("idle")
                    continue
                
                # 2. Processing phase
                talis_signals.transcript_received.emit(command)
                talis_signals.state_changed.emit("thinking")
                
                # We need to capture the results. Modify process_command to be more signal-friendly?
                # For now, we just run it. It calls speak() internally.
                talis_signals.state_changed.emit("executing")
                result = process_command(command)
                
                if result == "exit":
                    talis_signals.exit_requested.emit()
                    break
                
                talis_signals.state_changed.emit("idle")
                
            except Exception as e:
                logger.error(f"Worker Loop Error: {e}", exc_info=True)
                talis_signals.state_changed.emit("error")
                time.sleep(2) # Prevent rapid fire error loops
        
        logger.info("Talis GUI Worker stopped.")

    def stop(self):
        self._running = False
        self.wait()
