from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton
from PySide6.QtCore import Qt, QPoint
from gui.orb import OrbWidget
from gui.signals import talis_signals

class OverlayWidget(QWidget):
    def __init__(self):
        super().__init__()
        
        # 1. Window properties
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 2. Layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(5, 5, 5, 10)
        self.main_layout.setSpacing(5)
        
        # 🟢 Overlay Controls (Matte Monochrome)
        self.ctrl_layout = QHBoxLayout()
        self.ctrl_layout.setContentsMargins(0, 0, 5, 0)
        self.ctrl_layout.addStretch()
        
        for icon, func in [("_", self.showMinimized), ("✕", self.close)]:
            btn = QPushButton(icon)
            btn.setFixedSize(24, 24)
            btn.setObjectName("OverlayControl")
            btn.clicked.connect(func)
            self.ctrl_layout.addWidget(btn)
            
        # Interrupt (stop speech) button
        self.interrupt_btn = QPushButton("⏹")
        self.interrupt_btn.setFixedSize(28, 28)
        self.interrupt_btn.setObjectName("InterruptBtn")
        self.interrupt_btn.setToolTip("Stop speaking")
        self.interrupt_btn.clicked.connect(self._on_interrupt)
        self.ctrl_layout.addWidget(self.interrupt_btn)
            
        self.main_layout.addLayout(self.ctrl_layout)
        
        # 3. Orb
        self.orb = OrbWidget(self)
        self.main_layout.addWidget(self.orb, 0, Qt.AlignCenter)
        
        # 4. Transcript Label (Small) - Overlayed ON the Orb
        self.label = QLabel("Idle", self.orb)
        self.label.setObjectName("StatusText")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setGeometry(0, 0, 280, 280) # Same size as OrbWidget
        
        # 5. Drag behavior
        self.old_pos = None
        
        # 6. Signal Connections
        talis_signals.state_changed.connect(self._on_state_changed)
        talis_signals.transcript_received.connect(self._on_transcript)
        
    def _on_state_changed(self, state):
        if state == "idle":
            self.label.setText("Ready")
        else:
            self.label.setText(state.capitalize())
            
    def _on_transcript(self, text):
        # Only show a snippet in the overlay
        snippet = text[:30] + "..." if len(text) > 30 else text
        self.label.setText(snippet)
        
    def _on_interrupt(self):
        """Stop current TTS immediately."""
        from speak import stop_speaking
        stop_speaking()
        talis_signals.state_changed.emit("idle")

    # Allow dragging the overlay
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.old_pos = event.globalPos()

    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = QPoint(event.globalPos() - self.old_pos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPos()

    def mouseReleaseEvent(self, event):
        self.old_pos = None
