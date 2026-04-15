import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFontDatabase
from PySide6.QtCore import Qt

# Ensure local imports work
sys.path.append(os.getcwd())

from gui.main_window import MainWindow
from gui.overlay import OverlayWidget
from gui.worker import TalisWorker
from gui.signals import talis_signals
from config import logger

def load_fonts():
    """Load all Geist fonts dynamically."""
    font_dir = os.path.join("assets", "fonts", "static")
    if os.path.exists(font_dir):
        loaded_any = False
        for f in os.listdir(font_dir):
            if f.endswith(".ttf"):
                QFontDatabase.addApplicationFont(os.path.join(font_dir, f))
                loaded_any = True
        if loaded_any:
            logger.info("Geist font family loaded from assets.")
        else:
            logger.warning("No TTF files found in assets/fonts/static.")
    else:
        logger.info("assets/fonts/static not found. Falling back to system fonts.")

def main():
    app = QApplication(sys.argv)
    
    # 1. Styles
    load_fonts()
    with open(os.path.join("gui", "styles.qss"), "r") as f:
        app.setStyleSheet(f.read())
        
    # 2. Components
    dashboard = MainWindow()
    overlay = OverlayWidget()
    
    # Position overlay at bottom right by default
    screen = app.primaryScreen().geometry()
    overlay.move(screen.width() - 300, screen.height() - 350)
    
    dashboard.show()
    overlay.show()
    
    # 3. Start Voice Worker
    worker = TalisWorker()
    worker.start()
    
    # 4. Global Signal Connections
    talis_signals.exit_requested.connect(app.quit)
    
    # Handle cleanup on close
    def cleanup():
        worker.stop()
        logger.info("Talis GUI exited.")
        
    app.aboutToQuit.connect(cleanup)
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
