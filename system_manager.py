import os
import json
import time
import threading
import subprocess
import pyautogui
from datetime import datetime
from speak import speak
from config import REMINDERS_FILE, NOTES_FILE, SCREENSHOT_FOLDER, logger

# Global state for reminders (loaded on import)
def load_reminders():
    if os.path.exists(REMINDERS_FILE):
        try:
            with open(REMINDERS_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading reminders: {e}")
            return []
    return []

reminders_list = load_reminders()

def save_reminders():
    try:
        with open(REMINDERS_FILE, "w") as f:
            json.dump(reminders_list, f)
    except Exception as e:
        logger.error(f"Error saving reminders: {e}")

def add_reminder_time(delay_seconds, message):
    try:
        # 🟢 Track in main list as [Scheduled]
        time_display = f"{delay_seconds}s"
        if delay_seconds >= 60: time_display = f"{delay_seconds // 60}m"
        if delay_seconds >= 3600: time_display = f"{delay_seconds // 3600}h"
        
        scheduled_msg = f"[Scheduled in {time_display}] {message}"
        reminders_list.append(scheduled_msg)
        save_reminders()

        threading.Thread(
            target=delayed_reminder,
            args=(delay_seconds, message, scheduled_msg),
            daemon=True
        ).start()
        return True
    except Exception as e:
        logger.error(f"Error adding timed reminder: {e}")
        return False

def delayed_reminder(delay_seconds, message, original_scheduled_msg):
    logger.info(f"Setting delayed reminder for {delay_seconds}s: {message}")
    time.sleep(delay_seconds)
    
    # Remove from scheduled list and trigger
    if original_scheduled_msg in reminders_list:
        reminders_list.remove(original_scheduled_msg)
        save_reminders()
        
    speak(f"Reminder: {message}")
    logger.info(f"Triggered reminder: {message}")

def add_reminder_simple(message):
    if message:
        reminders_list.append(message)
        save_reminders()
        logger.info(f"Added reminder: {message}")
        return True
    return False

def get_reminders():
    return reminders_list

def remove_reminder(number_str):
    if str(number_str).isdigit():
        index = int(number_str) - 1
        if 0 <= index < len(reminders_list):
            removed = reminders_list.pop(index)
            save_reminders()
            logger.info(f"Removed reminder: {removed}")
            return removed
    return None

def take_note(note):
    if note:
        logger.info(f"Taking note: {note}")
        try:
            with open(NOTES_FILE, "a", encoding="utf-8") as f:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                f.write(f"[{timestamp}] {note}\n")
            return True
        except Exception as e:
            logger.error(f"Error saving note: {e}")
            return False
    return False

def show_notes():
    logger.info("Opening notes")
    if os.path.exists(NOTES_FILE):
        subprocess.Popen(["notepad", NOTES_FILE])
        return True
    return False

def take_screenshot():
    logger.info("Taking screenshot")
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_path = os.path.join(SCREENSHOT_FOLDER, f"screenshot_{timestamp}.png")
    try:
        screenshot = pyautogui.screenshot()
        screenshot.save(file_path)
        return True
    except Exception as e:
        logger.error(f"Error taking screenshot: {e}")
        return False

def system_power(action: str):
    logger.warning(f"System action requested: {action}")
    match action:
        case "lock":
            subprocess.Popen("rundll32.exe user32.dll,LockWorkStation")
            return True
        case "sleep":
            subprocess.Popen("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return True
        case "restart":
            subprocess.Popen("shutdown /r /t 0")
            return True
        case "shutdown":
            subprocess.Popen("shutdown /s /t 0")
            return True
    return False

def get_system_stats():
    """Fetches CPU and RAM stats using native WMIC commands."""
    stats = {"cpu": "Unknown", "ram_free": "Unknown", "ram_total": "Unknown"}
    try:
        # CPU Load
        cpu_out = subprocess.check_output("wmic cpu get loadpercentage", shell=True).decode()
        cpu_lines = [l.strip() for l in cpu_out.split("\n") if l.strip()]
        if len(cpu_lines) > 1: stats["cpu"] = f"{cpu_lines[1]}%"

        # Memory Info
        mem_out = subprocess.check_output("wmic OS get FreePhysicalMemory,TotalVisibleMemorySize /Value", shell=True).decode()
        for line in mem_out.split("\n"):
            if "FreePhysicalMemory" in line:
                kb = int(line.split("=")[1].strip())
                stats["ram_free"] = f"{round(kb / 1024 / 1024, 1)} GB"
            if "TotalVisibleMemorySize" in line:
                kb = int(line.split("=")[1].strip())
                stats["ram_total"] = f"{round(kb / 1024 / 1024, 1)} GB"
    except Exception as e:
        logger.error(f"Error fetching system stats: {e}")
    return stats
