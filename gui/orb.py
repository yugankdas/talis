from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QPainter, QColor, QRadialGradient, QPen
from gui.signals import talis_signals

class OrbWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(280, 280) # Significant increase to prevent clipping
        
        # State
        self._state = "idle"
        self._amplitude = 0.0
        self._target_radius = 1.0
        
        # Animatable Properties
        self._radius_mult = 1.0
        self._glow_alpha = 100
        self._spin_angle = 0
        
        # 1. Idle Breath (Slow/Fluid)
        self.idle_anim = QPropertyAnimation(self, b"radius_mult")
        self.idle_anim.setDuration(4000)
        self.idle_anim.setStartValue(1.0)
        self.idle_anim.setEndValue(1.06)
        self.idle_anim.setEasingCurve(QEasingCurve.InOutSine)
        self.idle_anim.setLoopCount(-1)
        self.idle_anim.start()
        
        # 2. Physics / Smoothing Timer
        self.phys_timer = QTimer(self)
        self.phys_timer.timeout.connect(self._apply_physics)
        self.phys_timer.start(16)
        
        # Signals
        talis_signals.state_changed.connect(self._on_state_changed)
        talis_signals.amplitude_received.connect(self._on_amplitude)
        
    @Property(float)
    def radius_mult(self): return self._radius_mult
    @radius_mult.setter
    def radius_mult(self, v): 
        self._radius_mult = v
        self.update()

    def _on_state_changed(self, state):
        self._state = state
        from PySide6.QtCore import QAbstractAnimation
        if state == "idle":
            if self.idle_anim.state() == QAbstractAnimation.Paused:
                self.idle_anim.resume()
        else:
            if self.idle_anim.state() == QAbstractAnimation.Running:
                self.idle_anim.pause()
        self.update()

    def _on_amplitude(self, amp):
        # Strict Amplitude Guard (Clamp at 1.8x to prevent clipping)
        self._target_radius = max(1.0, min(1.8, 1.0 + (amp * 1.5)))

    def _apply_physics(self):
        # 1. Modulated Peak Simulation for Speech
        if self._state == "speaking":
            import math, time
            t = time.time() * 25
            vibe = (math.sin(t) * 0.4 + math.sin(t * 0.7) * 0.3 + math.sin(t * 1.4) * 0.3)
            # Clamp simulation peaks too
            self._target_radius = max(1.0, min(1.8, 1.0 + max(0, vibe * 0.6)))
        
        # 2. Fluid Smoothing
        smoothing = 0.18 
        if self._state in ["listening", "speaking"]:
            self._radius_mult = self._radius_mult + (self._target_radius - self._radius_mult) * smoothing
            # Decay target back to base
            self._target_radius = max(1.0, self._target_radius - 0.04)
        
        # 3. Handle Thinking State
        if self._state == "thinking":
            self._spin_angle = (self._spin_angle + 6) % 360
            
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        cx, cy = self.width() / 2, self.height() / 2
        base_radius = 48 * self._radius_mult # Reduced base for high-amplitude swing room
        
        # 1. Soft Blue Glow (Outer)
        glow_color = QColor(76, 125, 255, 40)
        if self._state == "listening":
            glow_color = QColor(97, 214, 255, 80)
        elif self._state == "speaking":
             glow_color = QColor(97, 214, 255, 60)
        elif self._state == "error":
            glow_color = QColor(255, 76, 76, 100)
            
        # Increased glow radius for the higher workspace
        grad = QRadialGradient(cx, cy, base_radius + 50)
        grad.setColorAt(0.5, glow_color)
        grad.setColorAt(1.0, Qt.transparent)
        painter.setBrush(grad)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(int(cx - (base_radius+50)), int(cy - (base_radius+50)), 
                           int((base_radius+50)*2), int((base_radius+50)*2))
        
        # 2. Main Circle Outline
        pen = QPen(QColor(76, 125, 255, 200), 2)
        if self._state == "thinking":
            pen.setStyle(Qt.DashLine)
            painter.save()
            painter.translate(cx, cy)
            painter.rotate(self._spin_angle)
            painter.translate(-cx, -cy)
            
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(int(cx - base_radius), int(cy - base_radius), 
                           int(base_radius*2), int(base_radius*2))
        
        if self._state == "thinking":
            painter.restore()

        painter.end()
