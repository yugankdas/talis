import os
import logging
from datetime import datetime
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QPushButton, QFrame, QStackedWidget, QLabel, 
                             QPlainTextEdit, QFormLayout, QCheckBox, QSlider, QComboBox,
                             QScrollArea, QLineEdit)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve, QTimer, QDateTime, QObject, Signal
from PySide6.QtGui import QColor, QFontDatabase, QIcon

from gui.signals import talis_signals
from gui.orb import OrbWidget
from config import LOG_FILE, logger

import random
import string
import settings_manager

class GlitchLabel(QLabel):
    """Custom label with a 'decryption' typing animation."""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.full_text = text
        self.displayed_text = text
        self.char_index = 0
        self.glitch_count = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate_glitch)
        self.chars = string.ascii_letters + string.digits + "!@#$%^&*"
        self.revealed_chars = ""

    def setTextAnimated(self, text):
        """Show text instantly (for user input)."""
        self.timer.stop()
        self.full_text = text
        self.setText(text)

    def setTextGlitch(self, text):
        """Show text with the glitch decryption animation (for Talis output)."""
        self.full_text = text
        self.char_index = 0
        self.glitch_count = 0
        self.revealed_chars = ""
        self.timer.start(12)  # 12ms tick for fast glitch

    def _animate_glitch(self):
        if self.char_index >= len(self.full_text):
            self.timer.stop()
            self.setText(self.full_text)
            return

        target_char = self.full_text[self.char_index]
        
        # Space should reveal instantly
        if target_char == " ":
            self.revealed_chars += " "
            self.char_index += 1
            self.setText(self.revealed_chars)
            return

        if self.glitch_count < 5:
            # Show random char
            random_char = random.choice(self.chars)
            self.setText(self.revealed_chars + random_char)
            self.glitch_count += 1
        else:
            # Reveal real char
            self.revealed_chars += target_char
            self.setText(self.revealed_chars)
            self.glitch_count = 0
            self.char_index += 1

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 1. Window Config
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setMinimumSize(960, 680)
        self.setObjectName("MainShell")
        
        # Central Main Layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # 2. Top Bar
        self._init_top_bar()
        
        # 3. Horizontal Split (Sidebar + Content)
        self.body_layout = QHBoxLayout()
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(0)
        self.main_layout.addLayout(self.body_layout)
        
        # 4. Vertical Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(160) # Increased for Title Case text
        self._init_sidebar()
        self.body_layout.addWidget(self.sidebar)
        
        # 5. Main Content Stack
        self.content = QStackedWidget()
        self.body_layout.addWidget(self.content)
        
        self._init_pages()
        
        # 6. Log Tailing Logic
        self.log_timer = QTimer(self)
        self.log_timer.timeout.connect(self._update_logs)
        self.log_timer.start(500)
        self.last_log_pos = 0
        
        # Drag behavior logic
        self.old_pos = None

    def _init_top_bar(self):
        self.top_bar = QFrame()
        self.top_bar.setObjectName("TopBar")
        self.top_bar.setFixedHeight(54)
        layout = QHBoxLayout(self.top_bar)
        layout.setContentsMargins(20, 0, 10, 0)
        
        title = QLabel("Talis")
        title.setObjectName("AppTitle")
        layout.addWidget(title)
        
        layout.addStretch()
        
        # 🟢 Matte Monochrome Window Controls
        self.controls_layout = QHBoxLayout()
        self.controls_layout.setSpacing(5)
        
        self.max_btn = QPushButton("□")
        
        btns = [
            ("_", self.showMinimized),
            (self.max_btn, self.toggle_maximize),
            ("✕", self.close)
        ]
        
        # Interrupt TTS button
        interrupt_btn = QPushButton("⏹")
        interrupt_btn.setFixedSize(32, 32)
        interrupt_btn.setObjectName("WindowControl")
        interrupt_btn.setToolTip("Stop speaking")
        interrupt_btn.clicked.connect(self._on_interrupt)
        layout.addWidget(interrupt_btn)
        
        for item, func in btns:
            btn = item if isinstance(item, QPushButton) else QPushButton(item)
            btn.setFixedSize(32, 32)
            btn.setObjectName("WindowControl")
            btn.clicked.connect(func)
            self.controls_layout.addWidget(btn)
            
        layout.addLayout(self.controls_layout)
        
        self.main_layout.addWidget(self.top_bar)

    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
            self.max_btn.setText("□")
        else:
            self.showMaximized()
            self.max_btn.setText("₪")

    def _init_sidebar(self):
        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(0, 30, 0, 30)
        layout.setSpacing(4)
        
        # Title Case Navigation with Symbols
        menus = [
            ("⌂", "Home"),
            ("◎", "Activity"),
            ("☷", "Logs"),
            ("❖", "Automations"),
            ("⚙", "Settings")
        ]
        self.sidebar_btns = []
        for i, (symbol, text) in enumerate(menus):
            btn = QPushButton(f"{symbol}  {text}")
            btn.setFixedHeight(36)
            btn.setObjectName("SidebarBtn")
            btn.setProperty("active", "false")
            idx = i
            btn.clicked.connect(lambda checked=False, x=idx: self._on_nav_clicked(x))
            layout.addWidget(btn)
            self.sidebar_btns.append(btn)
        
        self.sidebar_btns[0].setProperty("active", "true")
        layout.addStretch()

    def _on_nav_clicked(self, index):
        # Update stack
        if index < self.content.count():
            self.content.setCurrentIndex(index)
        
        # Update active state for styles
        for i, btn in enumerate(self.sidebar_btns):
            active = "true" if i == index else "false"
            btn.setProperty("active", active)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _init_pages(self):
        # 1. Home Page
        home = QWidget()
        home.setObjectName("CenterArea")
        layout = QVBoxLayout(home)
        layout.setContentsMargins(60, 40, 60, 40)
        layout.setSpacing(10) # 🟢 Closer spacing for status
        layout.setAlignment(Qt.AlignCenter)
        
        # 1. The Orb
        self.orb = OrbWidget(home)
        layout.addWidget(self.orb, 0, Qt.AlignCenter)
        
        # 🟢 2. Status Indicator
        self.status_indicator = QLabel("◎ IDLE")
        self.status_indicator.setObjectName("StatusIndicator")
        self.status_indicator.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_indicator, 0, Qt.AlignCenter)

        # 3. Transcript (Animated)
        self.transcript = GlitchLabel("“How can I help you today, Sir?”")
        self.transcript.setObjectName("TranscriptLabel")
        self.transcript.setFixedWidth(600)
        self.transcript.setWordWrap(True)
        self.transcript.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.transcript, 0, Qt.AlignCenter)
        
        layout.addStretch()
        self.content.addWidget(home)
        
        # 2. Activity Feed (History)
        activity_page = QWidget()
        act_main_layout = QVBoxLayout(activity_page)
        act_main_layout.setContentsMargins(40, 40, 40, 0)
        
        act_main_layout.addWidget(QLabel("Recent Activity"))
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("ActivityContainer")
        
        self.activity_container = QWidget()
        self.activity_layout = QVBoxLayout(self.activity_container)
        self.activity_layout.setContentsMargins(0, 10, 0, 10)
        self.activity_layout.setSpacing(8)
        self.activity_layout.addStretch() 
        
        scroll.setWidget(self.activity_container)
        act_main_layout.addWidget(scroll)
        self.content.addWidget(activity_page)
        
        # 3. System Logs
        logs_page = QWidget()
        logs_layout = QVBoxLayout(logs_page)
        logs_layout.setContentsMargins(40, 40, 40, 40)
        
        header = QHBoxLayout()
        header.addWidget(QLabel("System Diagnostics"))
        clear_btn = QPushButton("Clear Session Logs")
        clear_btn.clicked.connect(self._clear_logs)
        header.addStretch()
        header.addWidget(clear_btn)
        logs_layout.addLayout(header)
        
        self.log_viewer = QPlainTextEdit()
        self.log_viewer.setReadOnly(True)
        self.log_viewer.setObjectName("LogConsole")
        logs_layout.addWidget(self.log_viewer)
        self.content.addWidget(logs_page)
        
        # 4. Automations (Macro Gallery)
        automations_page = QWidget()
        auto_layout = QVBoxLayout(automations_page)
        auto_layout.setContentsMargins(40, 40, 40, 40)
        auto_layout.addWidget(QLabel("Automation Macros"))
        
        macros_grid = QVBoxLayout()
        macros_grid.setSpacing(12)
        
        macros = [
            ("Deep Work", "Close all browser windows and open Notepad for focus.", "close browser and open notepad"),
            ("System Info", "Show system status and current time.", "what is time and date"),
            ("Morning Brief", "Get a summary of the day.", "good morning")
        ]
        
        for name, desc, cmd in macros:
            card = QFrame()
            card.setObjectName("AutomationCard")
            card_layout = QHBoxLayout(card)
            
            info = QVBoxLayout()
            m_title = QLabel(name)
            m_title.setObjectName("ActionTitle")
            m_desc = QLabel(desc)
            m_desc.setObjectName("ActionText")
            m_desc.setWordWrap(True)
            info.addWidget(m_title)
            info.addWidget(m_desc)
            
            card_layout.addLayout(info)
            card_layout.addStretch()
            
            run_btn = QPushButton("Run")
            run_btn.setFixedSize(60, 30)
            run_btn.clicked.connect(lambda checked=False, c=cmd: self._run_macro(c))
            card_layout.addWidget(run_btn)
            
            macros_grid.addWidget(card)
        
        auto_layout.addLayout(macros_grid)
        auto_layout.addStretch()
        self.content.addWidget(automations_page)
        
        # 5. Settings (Technical)
        settings_page = QWidget()
        settings_layout = QVBoxLayout(settings_page)
        settings_layout.setContentsMargins(40, 40, 40, 40)
        settings_layout.setSpacing(20)

        settings_layout.addWidget(self._settings_section_label("🎙  Voice & Listening"))
        
        form1 = QFormLayout()
        form1.setSpacing(14)
        form1.setLabelAlignment(Qt.AlignLeft)
        
        self.on_top_check = QCheckBox("Always on Top")
        self.on_top_check.toggled.connect(self._toggle_always_on_top)
        form1.addRow("Window Behavior", self.on_top_check)
        
        self.silence_slider = QSlider(Qt.Horizontal)
        self.silence_slider.setRange(5, 40)  # 0.5s–4.0s in units of 0.1s
        self.silence_slider.setValue(15)     # Default 1.5s
        self.silence_label = QLabel("1.5 s")
        self.silence_label.setStyleSheet("color: #4C7DFF;")
        self.silence_slider.valueChanged.connect(lambda v: self.silence_label.setText(f"{v/10:.1f} s"))
        row1 = QHBoxLayout()
        row1.addWidget(self.silence_slider)
        row1.addWidget(self.silence_label)
        form1.addRow("Silence Cutoff", row1)

        self.no_speech_slider = QSlider(Qt.Horizontal)
        self.no_speech_slider.setRange(10, 100)
        self.no_speech_slider.setValue(60)
        self.no_speech_label = QLabel("RMS 60")
        self.no_speech_label.setStyleSheet("color: #4C7DFF;")
        self.no_speech_slider.valueChanged.connect(lambda v: self.no_speech_label.setText(f"RMS {v}"))
        row2 = QHBoxLayout()
        row2.addWidget(self.no_speech_slider)
        row2.addWidget(self.no_speech_label)
        form1.addRow("Voice Threshold", row2)
        
        settings_layout.addLayout(form1)
        settings_layout.addWidget(self._settings_section_label("🤖  LLM & Parsing"))
        
        form2 = QFormLayout()
        form2.setSpacing(14)
        form2.setLabelAlignment(Qt.AlignLeft)

        # Load current settings
        settings = settings_manager.load_settings()

        # Groq API Key (Masked)
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setText(settings.get("groq_api_key", ""))
        self.api_key_input.setPlaceholderText("Enter your Groq API Key...")
        self.api_key_input.textChanged.connect(self._update_api_key)
        form2.addRow("Groq API Key", self.api_key_input)

        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma2-9b-it"
        ])
        current_model = settings.get("model", "llama-3.3-70b-versatile")
        self.model_combo.setCurrentText(current_model)
        form2.addRow("Groq Model", self.model_combo)
        self.model_combo.currentTextChanged.connect(self._update_llm_model)
        
        self.temp_slider = QSlider(Qt.Horizontal)
        self.temp_slider.setRange(0, 10)
        current_temp = int(settings.get("temperature", 0.2) * 10)
        self.temp_slider.setValue(current_temp)
        self.temp_label = QLabel(f"{current_temp/10:.1f}")
        self.temp_label.setStyleSheet("color: #4C7DFF;")
        self.temp_slider.valueChanged.connect(self._update_temperature)
        
        row3 = QHBoxLayout()
        row3.addWidget(self.temp_slider)
        row3.addWidget(self.temp_label)
        form2.addRow("Temperature", row3)
        
        settings_layout.addLayout(form2)
        settings_layout.addWidget(self._settings_section_label("🔊  Actions"))
        
        action_row = QHBoxLayout()
        
        interrupt_btn = QPushButton("⏹  Stop Speaking")
        interrupt_btn.setObjectName("InterruptBtn")
        interrupt_btn.setFixedHeight(36)
        interrupt_btn.clicked.connect(self._on_interrupt)
        action_row.addWidget(interrupt_btn)
        
        clear_mem_btn = QPushButton("🗑  Clear Memory")
        clear_mem_btn.setFixedHeight(36)
        clear_mem_btn.clicked.connect(self._clear_memory)
        action_row.addWidget(clear_mem_btn)
        
        clear_log_btn = QPushButton("📋  Clear Logs")
        clear_log_btn.setFixedHeight(36)
        clear_log_btn.clicked.connect(self._clear_logs)
        action_row.addWidget(clear_log_btn)
        
        settings_layout.addLayout(action_row)
        settings_layout.addStretch()
        self.content.addWidget(settings_page)

        # Connect signals
        talis_signals.state_changed.connect(self._update_state)
        talis_signals.transcript_received.connect(self._update_user_transcript)
        talis_signals.transcript_received.connect(self._add_activity_item)
        talis_signals.feedback_received.connect(self._update_talis_response)

    def _run_macro(self, command):
        talis_signals.command_queue.put(command)

    def _add_activity_item(self, text):
        if not text: return
        
        item = QFrame()
        item.setObjectName("ActivityItem")
        layout = QHBoxLayout(item)
        
        time_str = QDateTime.currentDateTime().toString("hh:mm")
        time_lbl = QLabel(time_str)
        time_lbl.setStyleSheet("color: #4C7DFF; font-family: 'Geist Mono'; font-size: 11px;")
        
        msg_lbl = QLabel(text)
        msg_lbl.setObjectName("ActionTitle")
        
        layout.addWidget(time_lbl)
        layout.addWidget(msg_lbl)
        layout.addStretch()
        
        # Insert at top
        self.activity_layout.insertWidget(0, item)

    def _toggle_always_on_top(self, checked):
        flags = self.windowFlags()
        if checked:
            flags |= Qt.WindowStaysOnTopHint
        else:
            flags &= ~Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.show() 

    def _clear_logs(self):
        try:
            with open(LOG_FILE, 'w') as f:
                f.write(f"--- LOG CLEARED AT {datetime.now()} ---\n")
            self.log_viewer.clear()
        except Exception as e:
            logger.error(f"Failed to clear logs: {e}")

    def _update_logs(self):
        if not os.path.exists(LOG_FILE):
            return
        
        try:
            with open(LOG_FILE, 'r') as f:
                f.seek(self.last_log_pos)
                new_data = f.read()
                if new_data:
                    self.log_viewer.appendPlainText(new_data.strip())
                    self.last_log_pos = f.tell()
        except Exception as e:
            pass

    def _update_state(self, state):
        """Updates the centralized status indicator with color-coded feedback."""
        # state: idle, listening, processing, speaking
        status_map = {
            "idle": ("◎ IDLE", "#666666"),
            "listening": ("● LISTENING", "#4C7DFF"),
            "processing": ("❖ PROCESSING", "#FFFFFF"),
            "speaking": ("◎ SPEAKING", "#00FF99")
        }
        text, color = status_map.get(state.lower(), ("◎ IDLE", "#666666"))
        self.status_indicator.setText(text)
        self.status_indicator.setStyleSheet(f"color: {color};")
        
    def _update_user_transcript(self, text):
        """Shows user's spoken command instantly (no glitch)."""
        if text:
            self.transcript.setTextAnimated(f"You: {text}")

    def _update_talis_response(self, text):
        """Shows Talis response with glitch animation."""
        if text:
            self.transcript.setTextGlitch(f"Talis: {text}")

    def _on_interrupt(self):
        """Stop TTS immediately."""
        from speak import stop_speaking
        stop_speaking()
        talis_signals.state_changed.emit("idle")
        self.transcript.setTextAnimated("[Interrupted]")
    
    def _settings_section_label(self, text):
        """Creates a styled section header label for the settings page."""
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "color: #4C7DFF; font-size: 11px; font-family: 'Geist Mono'; "
            "letter-spacing: 1px; padding-top: 8px; border-bottom: 1px solid #182330; padding-bottom: 4px;"
        )
        return lbl
    
    def _update_llm_model(self, model_name):
        """Updates the active Groq model used by the LLM parser."""
        settings_manager.update_setting("model", model_name)
        logger.info(f"LLM Model settings updated to: {model_name}")

    def _update_api_key(self, api_key):
        """Updates the Groq API Key."""
        settings_manager.update_setting("groq_api_key", api_key)
        logger.info("Groq API Key updated in settings.")

    def _update_temperature(self, value):
        """Updates the LLM temperature setting."""
        temp = value / 10.0
        self.temp_label.setText(f"{temp:.1f}")
        settings_manager.update_setting("temperature", temp)
    
    def _clear_memory(self):
        """Clears Talis persistent memory (contacts and shortcuts)."""
        try:
            import memory_manager, json, os
            empty = {"contacts": {}, "shortcuts": {}}
            with open(memory_manager.MEMORY_FILE, "w") as f:
                json.dump(empty, f)
            logger.info("Memory cleared by user.")
            self.transcript.setTextAnimated("Memory cleared.")
        except Exception as e:
            logger.error(f"Failed to clear memory: {e}")

    # 🟢 Robust Drag Implementation
    # We allow dragging from anywhere that isn't a button/input
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.old_pos = event.globalPos()

    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPos() - self.old_pos
            self.move(self.pos() + delta)
            self.old_pos = event.globalPos()

    def mouseReleaseEvent(self, event):
        self.old_pos = None
