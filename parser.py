import re

# Filler words to remove during normalization
FILLERS = [
    "talis", "dallas", "tell us", "tales", "tally", "tallis", "tully",
    "please", "could you", "can you", "would you", "for me", "just"
]

# Intent alias dictionary
INTENTS = {
    "open_app": ["open", "launch", "start"],
    "close_app": ["close", "stop"],
    "google_search": ["search google for", "google", "look up", "search"],
    "youtube_search": ["search youtube for", "youtube", "find"],
    "new_tab": ["new tab", "open new tab"],
    "close_tab": ["close tab", "close this tab"],
    "fullscreen": ["go fullscreen", "fullscreen", "full screen", "enter full screen", "maximize screen"],
    "volume_up": ["volume up", "increase volume", "turn up the volume"],
    "volume_down": ["volume down", "decrease volume", "turn down the volume"],
    "media_pause": ["pause music", "pause video", "pause"],
    "media_play": ["play music", "resume music", "resume", "play"],
    "media_next": ["next song", "next track", "skip song", "skip"],
    "media_prev": ["previous song", "last song", "previous track", "go back"],
    "remove_reminder": ["remove reminder", "delete reminder", "clear reminder", "cancel reminder"],
    "system_info": ["system status", "system info", "internal health", "status report", "check health"],
    "morning_brief": ["morning brief", "good morning", "briefing", "update me", "morning briefing"],
    "timed_reminder": ["remind me in"],
    "simple_reminder": ["remind me to"],
    "type_text": ["type"],
    "take_note": ["take note"],
    "screenshot": ["take a screenshot", "screenshot", "capture screen"],
    "copy": ["copy this", "copy"],
    "paste": ["paste this", "paste here", "paste"],
    "cut": ["cut this", "cut"],
    "save": ["save this", "save file", "save"],
    "select_all": ["select all", "select everything"],
    "wait": ["wait", "pause for"],
    "remember_item": ["remember that"],
    "get_contact": ["what is"],
    "run_shortcut": ["start", "run"],
    "system_lock": ["system lock", "lock pc", "lock computer", "lock screen", "lock system", "lock"],
    "system_sleep": ["system sleep", "sleep pc", "sleep computer", "put to sleep", "sleep"],
    "system_restart": ["system restart", "restart pc", "restart computer", "reboot", "restart"],
    "system_shutdown": ["system shutdown", "shutdown pc", "shutdown computer", "turn off", "shutdown"],
    "mouse_move": ["move mouse"],
    "mouse_click": ["click mouse", "click", "double click"],
    "scroll": ["scroll up", "scroll down", "scroll"],
    "press_key": ["press key", "press"],
    "get_weather": ["what is the weather", "what's the weather", "weather in", "weather"],
    "minimize": ["minimize", "minimise", "hide window", "hide this window", "put away"],
    "exit": ["exit", "quit", "stop", "you may leave", "leave", "dismissed"],
}

def normalize(command: str) -> str:
    """Lowercase, remove filler words, and collapse spaces."""
    command = command.lower().strip()
    
    # Remove fillers
    for filler in FILLERS:
        # Use regex to replace fillers as whole words only
        command = re.sub(rf'\b{re.escape(filler)}\b', '', command)
    
    # Collapse multiple spaces
    command = re.sub(r'\s+', ' ', command).strip()
    return command

def detect_intent(command: str) -> tuple[str | None, str | None]:
    """Returns the matched intent and matched alias by checking longest aliases first."""
    norm_cmd = normalize(command)
    
    # Flatten and sort all aliases by length descending to prevent 'close' stealing 'close tab'
    all_aliases = []
    for intent, aliases in INTENTS.items():
        for alias in aliases:
            all_aliases.append((alias, intent))
            
    all_aliases.sort(key=lambda x: len(x[0]), reverse=True)
    
    for alias, intent in all_aliases:
        if norm_cmd.startswith(alias):
            return intent, alias
            
    return None, None

def parse_time_to_seconds(time_str: str) -> int:
    """Converts strings like '10 minutes' or '1 hour' to seconds."""
    total_seconds = 0
    patterns = {
        r'(\d+)\s*hour': 3600,
        r'(\d+)\s*min': 60,
        r'(\d+)\s*sec': 1
    }
    
    found = False
    for pattern, multiplier in patterns.items():
        match = re.search(pattern, time_str)
        if match:
            total_seconds += int(match.group(1)) * multiplier
            found = True
            
    return total_seconds if found else 0

def parse_command(command: str) -> dict | list | None:
    """Parses a command string into structured intent dictionaries with intelligent splitting."""
    norm_full = normalize(command)
    
    # 1. Identify potential split points
    # We only split if 'and' or 'then' is followed by a known intent alias
    delimiters = [r"\band\b", r"\bthen\b", r"\bafter that\b", r"\bfollowed by\b", r";"]
    pattern = "|".join(delimiters)
    
    is_memory = any(norm_full.startswith(alias) for alias in INTENTS["remember_item"])
    if is_memory:
        raw_commands = [command]
    else:
        # Initial candidates for split
        parts = [p.strip() for p in re.split(pattern, command) if p.strip()]
        
        if len(parts) <= 1:
            raw_commands = parts
        else:
            # Context-aware merging:
            # If a part doesn't start with an intent, merge it back to the previous one
            merged = []
            for p in parts:
                p_norm = normalize(p)
                p_intent, _ = detect_intent(p_norm)
                
                if p_intent and merged:
                    merged.append(p)
                elif not merged:
                    merged.append(p)
                else:
                    # Re-join with the delimiter (best guess is 'and')
                    merged[-1] = f"{merged[-1]} and {p}"
            raw_commands = merged

    results = []
    for raw in raw_commands:
        norm = normalize(raw)
        if not norm:
            continue
            
        intent, alias = detect_intent(norm)
        
        parsed = {"intent": intent, "raw": raw, "normalized": norm}
        
        if intent == "open_app" or intent == "close_app":
            target = norm.replace(alias, "", 1).strip()
            parsed["target"] = target
            
        elif intent == "google_search" or intent == "youtube_search":
            query = norm.replace(alias, "", 1).strip()
            parsed["query"] = query
            
        elif intent == "timed_reminder":
            # "remind me in 10 minutes to drink water"
            # alias is "remind me in"
            # remaining: "10 minutes to drink water"
            content = norm.replace(alias, "", 1).strip()
            if " to " in content:
                time_part, msg_part = content.split(" to ", 1)
                parsed["delay"] = parse_time_to_seconds(time_part)
                parsed["message"] = msg_part.strip()
            else:
                parsed["intent"] = None # Incomplete
                
        elif intent == "simple_reminder":
             parsed["message"] = norm.replace(alias, "", 1).strip()

        elif intent == "type_text":
            parsed["text"] = norm.replace(alias, "", 1).strip()
            
        elif intent == "take_note":
            parsed["content"] = norm.replace(alias, "", 1).strip()
            
        elif intent == "wait":
            content = norm.replace(alias, "", 1).strip()
            parsed["seconds"] = parse_time_to_seconds(content)
            
        elif intent == "mouse_move":
            content = norm.replace(alias, "", 1).strip()
            parsed["direction"] = "up"
            for d in ["up", "down", "left", "right"]:
                if d in content:
                    parsed["direction"] = d
                    break
            amount_match = re.search(r'\d+', content)
            parsed["amount"] = int(amount_match.group()) if amount_match else 100
            
        elif intent == "mouse_click":
            parsed["double"] = "double" in norm
            parsed["button"] = "right" if "right" in norm else "left"
            
        elif intent == "scroll":
            parsed["direction"] = "up" if "up" in norm else "down"
            
        elif intent == "press_key":
            parsed["key"] = norm.replace(alias, "", 1).strip()
            
        elif intent == "get_weather":
            parsed["location"] = norm.replace(alias, "", 1).strip()
            
        elif intent == "remember_item":
            # "remember that Rahul is rahul@gmail.com" OR "remember that coding mode means ..."
            content = norm.replace(alias, "", 1).strip()
            if " means " in content:
                parsed["sub_intent"] = "remember_shortcut"
                name, workflow = content.split(" means ", 1)
                parsed["name"] = name.strip()
                parsed["workflow_text"] = workflow.strip()
            elif " is " in content:
                parsed["sub_intent"] = "remember_contact"
                name, value = content.split(" is ", 1)
                parsed["name"] = name.strip()
                parsed["value"] = value.strip()
            else:
                parsed["intent"] = None # Incomplete
                
        elif intent == "get_contact":
            # "what is Rahul's email" -> "Rahul's email"
            name = norm.replace(alias, "", 1).strip()
            # Basic cleanup for possessives
            name = name.replace("'s email", "").replace("'s number", "").replace("'s", "").strip()
            parsed["name"] = name
            
        elif intent == "run_shortcut":
            # "start coding mode"
            parsed["name"] = norm.replace(alias, "", 1).strip()
            
        results.append(parsed)
        
    if not results:
        return None
    return results if len(results) > 1 else results[0]
