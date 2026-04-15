# Talis Assistant: Project Context & Roadmap

Talis is envisioned as a high-fidelity desktop agent—inspired by the spirit of **OpenClaw**—designed to be a seamless, voice-controlled extension of the user's computer.

## 🌟 Core Vision
Talis is more than a command script; it is a **Desktop Agent**:
- **Voice First**: Natural conversation as the primary interaction method.
- **Deep Automation**: Capable of managing files, browser tabs, and system settings.
- **Intelligent Fallback**: Uses LLMs (Large Language Models) not as a primary driver, but as a sophisticated semantic parser and fallback layer.
- **Professional Persona**: A premium experience that feels like a real product, addressing the user as **"Yugaank"** or **"Sir"**.

---

## 🏗️ Current Architecture (Refined & Modular)
The project has evolved from a monolithic script into a 10+ module system:

| Module | Responsibility |
| :--- | :--- |
| **`main.py`** | Entry point; runs the listening loop and high-level error handling. |
| **`processor.py`** | The dispatcher; manages command history, escalation to LLM, and aggregated feedback. |
| **`llm_manager.py`** | Smart parser using Groq (Llama-3); generates unified feedback and handles general chat. |
| **`listen.py`** | Dynamic listener with auto-calibration and 1.5s silence detection. |
| **`speak.py`** | PowerShell-based TTS with phonetic normalization (Talis -> Taeliss, etc). |
| **`parser.py`** | Fast local regex-based parser with command normalization. |
| **`browser_manager.py`** | Search automation and window-aware tab management (Chrome, Edge, Brave). |
| **`system_manager.py`** | Notes, reminders, screenshots, and system power controls. |
| **`automation_manager.py`** | Global hotkeys, keyboard simulation, and media controls. |
| **`memory_manager.py`** | Persistent storage for contacts and user-defined shortcuts. |
| **`config.py`** | Central settings, portable paths, and automated logging. |

| **`gui/main_window.py`**| The central dashboard, showing logs, transcripts, automations, and settings. |
| **`gui/overlay.py`** | A floating, draggable pip window with a custom animated orb and playback controls. |
| **`gui/orb.py`** | A premium, custom-painted rotating neon circle that reacts to speech amplitude. |
| **`gui/worker.py`** | A QThread manager running `listen()` and `processor()` without blocking the UI. |

---

## 🛠️ Key Systems Implemented

### 1. The Chaining Engine
Talis supports multi-step workflows joined by "and", "then", or even simple spaces.
- **Implicit Chaining**: Smart detection of multiple verbs in a single sentence.
- **Unified Feedback**: Aggregates all steps (including "Wait" commands) into a single, elegant summary.
- **LLM Fallback Override**: For complex parsing like "open reddit wait 10 seconds and close it".

### 2. Premium GUI & Interruption
- **Real-time State Sync**: Beautiful interface changes states between Idle, Listening, Processing, and Speaking.
- **Matte Dark Aesthetic**: Uses the *Geist* font family with precise styling, neon accents, and minimalist controls.
- **True Interrupt**: At any point during speech generation, clicking the "⏹" button terminates the TTS immediately.

### 3. Smart Parser Escalation
A hybrid approach to reliability:
- **Fast Path**: Local regex-based matching for simple commands. Resolves multi-word intents efficiently (e.g., distinguishing "close" from "close tab").
- **Smart Path**: If a command is complex or "Greedy" (e.g., "Google news open notepad"), it escalates to the LLM to prevent misinterpreted searches.

---

## 🚀 Roadmap & Correct Future Order

### ✅ Phase 1: Stability & Intelligence (Done)
- [x] **LLM Fallback**: Implemented via `llm_manager.py`.
- [x] **Command Chaining**: Full support for sequential workflows.
- [x] **Unified Feedback**: Sophisticated summary generation.
- [x] **Window Focus**: Robust browser extraction for keyboard shortcuts.
- [x] **GUI Dashboard**: Premium interface completed.

### ⏳ Phase 2: Reliability & Refactoring
- [ ] **Wake Word**: Implement a background "Always Listening" trigger (e.g., Porcupine).
- [ ] **Background Mode**: Add a system tray icon.
- [ ] **Module Split**: Divide `automation_manager.py` into specialized files.

### 📧 Phase 3: External Integrations
- [ ] **Gmail**: Automated email reading/drafting.
- [ ] **Calendar**: Managing events and reminders.
- [ ] **Browser Automation**: Selenium/Playwright instead of purely macro-based shortcuts.

---

## 📜 Project Log (Persistent Paths)
- **Entry Point**: `python talis_gui.py`
- **Log File**: `~/Documents/Talis/talis.log`
- **Memory Store**: `~/Documents/Talis/memory.json`
- **Persona Name**: **Talis** (pronounced *Taeliss*)
- **Default Address**: **Sir** or **Yugaank**
