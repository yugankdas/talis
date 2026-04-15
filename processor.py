import subprocess
import webbrowser
import os
import re
import time
from datetime import datetime
from speak import speak
from config import APPS, WEBSITES, FOLDERS, PROCESSES, logger, get_session_context

import browser_manager
import automation_manager
import system_manager
import parser
import memory_manager
import llm_manager

# State for confirmation logic
pending_action = None

# Command history list (local in-memory)
command_history = []

# Whitelist of intents the LLM is allowed to trigger
ALLOWED_INTENTS = {
    "open_app", "close_app", "google_search", "youtube_search", 
    "new_tab", "close_tab", "volume_up", "volume_down", 
    "media_pause", "media_play", "media_next", "media_prev",
    "timed_reminder", "simple_reminder", "show_reminders", "remove_reminder",
    "take_note", "show_notes", "screenshot", "copy", "paste", "cut", 
    "save", "select_all", "wait", "exit", "system_info", "morning_brief", "minimize",
    "remember_item", "get_contact", "run_shortcut", "chat",
    "system_lock", "system_sleep", "system_restart", "system_shutdown",
    "mouse_move", "mouse_click", "scroll", "press_key", "get_weather"
}

def validate_intent(parsed):
    """Ensures parsed object(s) only contains allowed intents."""
    if not parsed:
        return None
    
    steps = parsed if isinstance(parsed, list) else [parsed]
    for step in steps:
        if step.get("intent") not in ALLOWED_INTENTS:
            logger.warning(f"BLOCKED: Intent '{step.get('intent')}' is not in the allowed list.")
            return None
    return parsed

def handle_intent(parsed: dict, suppress_feedback=False):
    """Dispatches actions based on structured intent."""
    global pending_action
    intent = parsed.get("intent")
    ctx = get_session_context()
    user_name = ctx["user"]
    
    if not intent:
        return None

    result_data = {"intent": intent, "status": "success", "data": ""}

    if intent == "chat":
        # Handle general knowledge or conversation
        message = parsed.get("message", "")
        if message:
            # We always speak chat messages immediately. 
            speak(message)
            result_data["data"] = message
            result_data["speak_done"] = True
            return result_data
        return False

    if intent == "wait":
        seconds = parsed.get("seconds", 0)
        time.sleep(seconds)
        result_data["data"] = f"{seconds} seconds"
        return result_data

    if intent == "open_app":
        target = parsed.get("target")
        if not target:
            return False
            
        target_lower = target.lower().strip()
        result_data["data"] = target
        
        if target_lower in APPS:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", target_lower))
            flags = subprocess.CREATE_NEW_CONSOLE if target_lower in ["powershell", "command prompt"] else 0
            subprocess.Popen(APPS[target_lower], creationflags=flags)
        elif target_lower in WEBSITES:
            browser_manager.open_website(target_lower)
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", target_lower))
        elif target_lower in FOLDERS:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", target_lower))
            subprocess.Popen(f'explorer "{FOLDERS[target_lower]}"')
        else:
            # Transparently check if the user actually meant a workflow shortcut
            wf = memory_manager.get_shortcut(target_lower)
            if wf:
                if not suppress_feedback: speak(llm_manager.generate_feedback("run_shortcut", "success", target_lower))
                execute_command(wf)
                result_data["data"] = target_lower
                return result_data
                
            logger.info(f"Target '{target}' not found in dicts. Trying Windows Search fallback.")
            try:
                import pyautogui
                pyautogui.press('win')
                time.sleep(0.5)
                pyautogui.write(target, interval=0.02)
                time.sleep(0.5)
                pyautogui.press('enter')
                
                if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", target))
                result_data["data"] = target
            except Exception as e:
                logger.error(f"Fallback open_app failed: {e}")
                msg = f"I do not know how to open {target}, {user_name}."
                if not suppress_feedback: speak(msg)
                result_data["status"] = "error"
        return result_data

    if intent == "close_app":
        target = parsed.get("target")
        if not target:
            return False
            
        target_lower = target.lower().strip()
        if target_lower in PROCESSES:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", target_lower))
            subprocess.run(["taskkill", "/f", "/im", PROCESSES[target_lower]], capture_output=True)
        else:
            if not suppress_feedback: speak(f"I do not know how to close {target}, {user_name}.")
        return result_data

    if intent == "google_search":
        query = parsed.get("query")
        browser_manager.google_search(query)
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", query))
        result_data["data"] = query
        return result_data

    if intent == "youtube_search":
        query = parsed.get("query")
        browser_manager.youtube_search(query)
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", query))
        result_data["data"] = query
        return result_data

    if intent == "new_tab":
        browser_manager.browser_control("new_tab")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data

    if intent == "close_tab":
        browser_manager.browser_control("close_tab")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data

    if intent == "fullscreen":
        browser_manager.browser_control("fullscreen")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data
    
    if intent == "volume_up": automation_manager.media_control("volume_up"); return result_data
    if intent == "volume_down": automation_manager.media_control("volume_down"); return result_data
    
    if intent == "media_pause": automation_manager.media_control("pause"); return result_data
    if intent == "media_play": automation_manager.media_control("play"); return result_data
    if intent == "media_next": automation_manager.media_control("next"); return result_data
    if intent == "media_prev": automation_manager.media_control("previous"); return result_data

    if intent == "timed_reminder":
        msg = parsed.get("message")
        delay = parsed.get("delay")
        if system_manager.add_reminder_time(delay, msg):
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", msg))
            result_data["data"] = f"{msg} in {delay}s"
            return result_data
        return False
        
    if intent == "simple_reminder":
        msg = parsed.get("message")
        if system_manager.add_reminder_simple(msg):
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", msg))
            result_data["data"] = msg
            return result_data
        return False

    if intent == "show_reminders":
        reminders = system_manager.get_reminders()
        if reminders:
            list_text = ", ".join([f"{i}. {r}" for i, r in enumerate(reminders, 1)])
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", list_text))
            result_data["data"] = list_text
        else:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "error", "no reminders"))
            result_data["status"] = "error"
        return result_data

    if intent == "remove_reminder":
        removed = system_manager.remove_reminder(parsed.get("number"))
        if removed:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", removed))
            result_data["data"] = removed
        else:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "error", "reminder not found"))
            result_data["status"] = "error"
        return result_data

    if intent == "type_text":
        automation_manager.keyboard_type(parsed.get("text"))
        result_data["data"] = parsed.get("text")
        return result_data
        
    if intent == "take_note":
        content = parsed.get("content")
        if system_manager.take_note(content):
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
            result_data["data"] = content
            return result_data
        return False

    if intent == "show_notes":
        if system_manager.show_notes():
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
            return result_data
        return False
        
    if intent == "screenshot":
        if system_manager.take_screenshot():
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
            return result_data
        return False

    if intent == "select_all":
        automation_manager.window_control("select_all")
        return result_data

    if intent in ["copy", "paste", "cut", "save"]:
        automation_manager.clipboard_hotkey(intent)
        return result_data
        
    if intent == "mouse_move":
        automation_manager.mouse_move(parsed.get("direction", "up"), int(parsed.get("amount", 100)))
        return result_data
        
    if intent == "mouse_click":
        automation_manager.mouse_click(parsed.get("button", "left"), parsed.get("double", False))
        return result_data
        
    if intent == "scroll":
        automation_manager.scroll(parsed.get("direction", "down"))
        return result_data
        
    if intent == "press_key":
        automation_manager.press_key(parsed.get("key", "enter"))
        return result_data
        
    if intent == "get_weather":
        location = parsed.get("location", "").strip()
        try:
            import urllib.request
            url = f"https://wttr.in/{location.replace(' ', '+')}?format=3" if location else "https://wttr.in/?format=3"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            weather_str = urllib.request.urlopen(req, timeout=3).read().decode('utf-8').strip()
            
            # format=3 outputs like: "London: ⛅️ +11°C"
            if not suppress_feedback:
                # Let LLM make it sound natural
                formal_resp = llm_manager.generate_feedback("get_weather", "success", weather_str)
                speak(formal_resp)
                
            browser_manager.google_search(f"Weather {location}")
            result_data["data"] = weather_str
            result_data["speak_done"] = True
        except Exception as e:
            logger.error(f"Weather API failed: {e}")
            query = f"Weather {location}".strip()
            browser_manager.google_search(query)
            if not suppress_feedback: speak(f"Here is the weather for {location}")
            result_data["data"] = "Fallback Google Search"
            result_data["speak_done"] = True
        return result_data

    if intent == "remember_item":
        sub = parsed.get("sub_intent")
        name = parsed.get("name")
        if sub == "remember_contact":
            val = parsed.get("value")
            if memory_manager.remember_contact(name, val):
                if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", f"{name} is {val}"))
                result_data["data"] = f"{name} info"
                return result_data
        elif sub == "remember_shortcut":
            wf_text = parsed.get("workflow_text")
            parsed_wf = parser.parse_command(wf_text)
            if parsed_wf:
                wf_list = parsed_wf if isinstance(parsed_wf, list) else [parsed_wf]
                if memory_manager.remember_shortcut(name, wf_list):
                    if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", f"shortcut {name}"))
                    result_data["data"] = f"shortcut {name}"
                    return result_data
        return False

    if intent == "get_contact":
        name = parsed.get("name")
        val = memory_manager.get_contact(name)
        if val:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", f"{name}: {val}"))
            result_data["data"] = f"{name} is {val}"
        else:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "error", f"unknown contact {name}"))
            result_data["status"] = "error"
        return result_data

    if intent == "run_shortcut":
        name = parsed.get("name")
        result_data["data"] = name
        wf = memory_manager.get_shortcut(name)
        if wf:
            if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success", name))
            execute_command(wf)
            return result_data
        else:
            if not suppress_feedback: speak(f"I don't have a shortcut named {name}, {user_name}.")
            result_data["status"] = "error"
        return result_data

    if intent == "system_lock":
        system_manager.system_power("lock")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data

    if intent == "system_sleep":
        system_manager.system_power("sleep")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data

    if intent == "system_restart":
        system_manager.system_power("restart")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data

    if intent == "system_shutdown":
        system_manager.system_power("shutdown")
        if not suppress_feedback: speak(llm_manager.generate_feedback(intent, "success"))
        return result_data

    if intent == "system_info":
        stats = system_manager.get_system_stats()
        ctx = get_session_context()
        report = f"System Status Report, Sir.\nTime: {ctx['time']}\nDate: {ctx['date']}\nCPU Load: {stats['cpu']}\nRAM Free: {stats['ram_free']} of {stats['ram_total']}"
        if not suppress_feedback:
            # We use chat to make it sound nice
            formal_resp = llm_manager.generate_feedback("system_info", "success", report)
            speak(formal_resp)
        result_data["data"] = report
        return result_data

    if intent == "morning_brief":
        stats = system_manager.get_system_stats()
        ctx = get_session_context()
        reminders = system_manager.get_reminders()
        brief_data = {
            "time": ctx["time"],
            "date": ctx["date"],
            "stats": stats,
            "reminders": reminders
        }
        brief_text = llm_manager.generate_brief(brief_data)
        if not suppress_feedback: speak(brief_text)
        result_data["data"] = "Morning briefing delivered."
        return result_data

    if intent == "minimize":
        automation_manager.window_control("minimize")
        if not suppress_feedback:
            resp = llm_manager.generate_feedback(intent, "success", "window")
            speak(resp)
        result_data["data"] = "Minimized window."
        return result_data

    if intent == "exit":
        speak(f"Goodbye, {user_name}.")
        return "exit"

    return None

def execute_command(parsed):
    """Executes a single parsed command or a list of them silently first, then speaks once at the end."""
    if not parsed:
        return None
        
    steps = parsed if isinstance(parsed, list) else [parsed]
    logger.info(f"STARTING EXECUTION: {len(steps)} steps.")
    
    chain_results = []
    for i, step in enumerate(steps, 1):
        if len(steps) > 1:
            logger.info(f"Step {i}/{len(steps)}: Executing {step['intent']}")
            
        res = handle_intent(step, suppress_feedback=True)
        if res:
            if res == "exit": return "exit"
            if not res.get("speak_done"):
                chain_results.append(res)
    
    # Unified Feedback at the very end
    if chain_results:
        summary = llm_manager.generate_chain_feedback(chain_results)
        speak(summary)
    
    logger.info("EXECUTION COMPLETED.")
    return True

def is_ambiguous(parsed):
    """Checks if a single parsed intent looks like it might contain multiple commands."""
    if not isinstance(parsed, dict):
        return False
    
    intent = parsed.get("intent")
    # We mainly worry about "greedy" local parsing of searches, text, or apps
    if intent not in ["google_search", "youtube_search", "type_text", "take_note", "open_app", "close_app"]:
        return False
        
    # Get the payload that might contain other commands
    payload = parsed.get("query", "") or parsed.get("text", "") or parsed.get("content", "") or parsed.get("target", "")
    if not payload:
        return False
        
    payload_lower = payload.lower()
    
    # If the payload explicitly contains chain words, it's ambiguous
    if " and " in f" {payload_lower} " or " then " in f" {payload_lower} ":
        return True
    # If the payload contains other common verb aliases, it's ambiguous
    OTHER_VERBS = ["open", "close", "wait", "search", "stop", "exit", "screenshot", "remind"]
    for verb in OTHER_VERBS:
        if f" {verb} " in f" {payload_lower} ":
            return True
            
    return False

def process_command(command: str):
    ctx = get_session_context()
    user_name = ctx["user"]
    global pending_action
    logger.info(f"Processing command: {command}")
    
    clean_command = command.lower().strip()
    
    # 0. Handle Command History & Repeat functionality
    if clean_command == "what was my last command":
        if command_history:
            last_cmd = command_history[-1]["raw"]
            speak(llm_manager.generate_feedback("history_read", "success", last_cmd))
        else:
            speak(f"There is no command history yet, {user_name}.")
        return

    if clean_command == "show command history":
        if command_history:
            speak(llm_manager.generate_feedback("history_show", "success"))
            logger.info("Displaying command history")
            print("\n--- Command History ---")
            for i, entry in enumerate(command_history, 1):
                timestamp = entry["time"].strftime("%H:%M:%S")
                print(f"{i}. [{timestamp}] {entry['raw']}")
            print("------------------------\n")
        else:
            speak(f"There is no command history yet, {user_name}.")
        return

    if any(p in clean_command for p in ["repeat that", "repeat last command", "repeat last workflow"]):
        if command_history:
            last_entry = command_history[-1]
            logger.info(f"Repeating last command: {last_entry['raw']}")
            speak(llm_manager.generate_feedback("repeat", "success", last_entry['raw']))
            execute_command(last_entry["parsed"])
        else:
            speak(f"There is no command history yet, {user_name}.")
        return

    # 1. Try modern parser first
    parsed_result = parser.parse_command(command)
    
    # 2. Fallback to LLM if parser failed OR if the result is suspiciously "greedy" (ambiguous)
    needs_llm = not parsed_result or (isinstance(parsed_result, dict) and (parsed_result.get("intent") is None or is_ambiguous(parsed_result)))
    
    if needs_llm:
        logger.info("Primary parser failed or ambiguous, using LLM escalation")
        parsed_result = llm_manager.parse_with_llm(command)
        if parsed_result:
            logger.info(f"LLM successfully parsed: {parsed_result}")
            # Safety check
            parsed_result = validate_intent(parsed_result)
        
    if parsed_result:
        res = execute_command(parsed_result)
        
        # Store successful command in history
        if res is not False and res != "exit":
            command_history.append({
                "raw": command,
                "parsed": parsed_result,
                "time": datetime.now()
            })
            logger.info(f"Storing command in history: {command}")
            if len(command_history) > 10:
                command_history.pop(0)

        if res == "exit": return "exit"
        if res is not None: return

    # 3. Final Fallback (Catch-all)
    speak(f"I'm sorry, {user_name}. I was unable to process that request. Could you please rephrase?")
