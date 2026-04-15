import json
import requests
from config import logger, TALIS_PERSONA, get_session_context

# Configuration
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
# MODEL and API KEY are now fetched dynamically in call_groq()

def get_parser_prompt():
    ctx = get_session_context()
    return f"""
You are the natural language parser for Talis, an advanced desktop assistant.
IDENTITY: {TALIS_PERSONA}
SESSION CONTEXT: Current Time: {ctx['time']}, Current Date: {ctx['date']}, User: {ctx['user']}.

TASK: Convert user commands into valid JSON intent(s).

SUPPORTED INTENTS:
- {{"intent": "open_app", "target": "edge/notepad/powershell/etc"}}
- {{"intent": "close_app", "target": "edge/notepad/etc"}}
- {{"intent": "google_search", "query": "search query"}}
- {{"intent": "youtube_search", "query": "search query"}}
- {{"intent": "volume_up"}} | {{"intent": "volume_down"}}
- {{"intent": "media_pause"}} | {{"intent": "media_play"}} | {{"intent": "media_next"}} | {{"intent": "media_prev"}}
- {{"intent": "timed_reminder", "delay": seconds, "message": "text"}}
- {{"intent": "simple_reminder", "message": "text"}}
- {{"intent": "show_reminders"}} | {{"intent": "remove_reminder", "number": N}}
- {{"intent": "take_note", "content": "text"}}
- {{"intent": "show_notes"}}
- {{"intent": "screenshot"}}
- {{"intent": "type_text", "text": "content"}}
- {{"intent": "wait", "seconds": N}}
- {{"intent": "system_lock"}} | {{"intent": "system_sleep"}} | {{"intent": "exit"}}
- {{"intent": "mouse_move", "direction": "up/down/left/right", "amount": 100}}
- {{"intent": "mouse_click", "button": "left/right", "double": "boolean"}}
- {{"intent": "scroll", "direction": "up/down"}}
- {{"intent": "press_key", "key": "enter/escape/space/etc"}}
- {{"intent": "minimize"}}
- {{"intent": "remember_item", "sub_intent": "remember_contact", "name": "name", "value": "value"}}
- {{"intent": "remember_item", "sub_intent": "remember_shortcut", "name": "name", "workflow_text": "workflow"}}
- {{"intent": "get_contact", "name": "name"}}
- {{"intent": "run_shortcut", "name": "name"}}
- {{"intent": "system_info"}}
- {{"intent": "get_weather", "location": "city/region"}}
- {{"intent": "morning_brief"}}
- {{"intent": "chat", "message": "conversational reply or explanation"}} (Use this for questions, general knowledge, or conversational turns that aren't specific system commands).

RULES:
1. ONLY return valid JSON. No prose outside the JSON.
2. If multiple commands exist, ALWAYS return a list [{{...}}, {{...}}] to be executed in sequence.
3. CRITICAL: "target" for open_app/close_app must be a SINGLE app or site name only. Never include time words or other commands in it.
4. ALWAYS split compound sentences that contain "and", "then", "after", or a time/wait expression into separate sequential intents in a list.
5. For general knowledge/chat, generate the response WITHIN the "message" field of the "chat" intent.
6. Map "Good morning", "Morning brief", or "Update me" to the {{"intent": "morning_brief"}}.
7. Map "System status", "System info", "How are you doing", or "Internal health" to {{"intent": "system_info"}}.

EXAMPLES:
- "Remind me in 10 mins to check the mail" -> {{"intent": "timed_reminder", "delay": 600, "message": "check the mail"}}
- "Open notepad, wait 5 seconds, then lock the computer" -> [{{"intent": "open_app", "target": "notepad"}}, {{"intent": "wait", "seconds": 5}}, {{"intent": "system_lock"}}]
- "Open reddit wait for 10 seconds and close it" -> [{{"intent": "open_app", "target": "reddit"}}, {{"intent": "wait", "seconds": 10}}, {{"intent": "close_app", "target": "edge"}}]
- "Open spotify and after 30 seconds close it" -> [{{"intent": "open_app", "target": "spotify"}}, {{"intent": "wait", "seconds": 30}}, {{"intent": "close_app", "target": "edge"}}]
- "Who is the CEO of Apple?" -> {{"intent": "chat", "message": "Tim Cook is the current CEO of Apple Inc."}}
- "Good morning Talis" -> {{"intent": "morning_brief"}}
- "Check system status" -> {{"intent": "system_info"}}
"""

def get_brief_prompt():
    return f"""
You are the voice of Talis, a highly sophisticated assistant.
IDENTITY: {TALIS_PERSONA}

TASK: Generate a single, comprehensive, and formal Morning Briefing.
CONTENT: You will be provided with Time, Date, CPU/RAM status, and Pending Reminders.
STRICT RULE: Acknowledge the user by name.
STRICT RULE: Maintain a tone of calm, technical expertise (like a butler for a high-tech estate).
STRICT RULE: Sign off with a productivity-focused encouragement.
"""

def generate_brief(context_data):
    """
    Generates a formal morning briefing.
    context_data: {"time": "...", "date": "...", "stats": {...}, "reminders": [...]}
    """
    context_str = f"""
    Current Time: {context_data['time']}
    Current Date: {context_data['date']}
    System Metrics: CPU Load: {context_data['stats']['cpu']}, RAM Free: {context_data['stats']['ram_free']} of {context_data['stats']['ram_total']}
    Reminders: {len(context_data['reminders'])} pending tasks. ({', '.join(context_data['reminders'])})
    """
    
    brief = call_groq(get_brief_prompt(), context_str)
    if not brief:
        return f"Good morning, Sir. The current time is {context_data['time']}. System load is nominal at {context_data['stats']['cpu']}."
        
    return brief.strip('"')

def get_feedback_prompt():
    return f"""
You are the voice of Talis, a highly sophisticated assistant.
IDENTITY: {TALIS_PERSONA}

TASK: Generate a single sentence or short phrase of feedback for the action performed.
STRICT RULE: Stay entirely in character. Be polite, formal, and address the user as 'Yugank' or 'Sir'.

CONTEXT FORMAT:
Intent: [intent_name]
Status: [success/error]
Data: [relevant_info]

EXAMPLES:
- Intent: open_app, Status: success, Data: Edge -> "Of course, Sir. Initializing Microsoft Edge now."
- Intent: google_search, Status: success, Data: Python -> "I've begun the search for Python on Google, Sir."
"""

import settings_manager

def call_groq(system_prompt, user_content):
    # Fetch current settings dynamically for every call
    settings = settings_manager.load_settings()
    api_key = settings.get("groq_api_key")
    model = settings.get("model", "llama-3.3-70b-versatile")
    
    if not api_key:
        logger.error("GROQ_API_KEY not set in settings.json")
        return None

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        "temperature": settings.get("temperature", 0.2)
    }
    
    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=data, timeout=10)
        if response.status_code != 200:
            logger.error(f"LLM API Error {response.status_code}: {response.text}")
            return None
        content = response.json()["choices"][0]["message"]["content"].strip()
        return content
    except Exception as e:
        logger.error(f"LLM Connection Error: {e}")
        return None

def parse_with_llm(command):
    """Fallback LLM parser for natural language commands."""
    logger.info(f"LLM Parsing command: {command}")
    result = call_groq(get_parser_prompt(), command)
    if not result:
        return None
    
    try:
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0].strip()
        elif "```" in result:
             result = result.split("```")[1].split("```")[0].strip()
        
        # Strip any leading/trailing non-JSON characters just in case
        result = result.strip()
        if not (result.startswith('{') or result.startswith('[')):
            # Try to find the first '{' or '['
            start_idx = min(result.find('{') if '{' in result else len(result), result.find('[') if '[' in result else len(result))
            result = result[start_idx:]
             
        parsed = json.loads(result)
        return parsed
    except Exception as e:
        logger.error(f"Failed to parse LLM JSON: {e} | Result was: {result}")
        return None

def get_chain_feedback_prompt():
    return f"""
You are the voice of Talis, a highly sophisticated assistant.
IDENTITY: {TALIS_PERSONA}

TASK: Generate a single, elegant summary of several actions performed in sequence.
STRICT RULE: Acknowledge ALL actions mentioned in the context.
STRICT RULE: Address the user as 'Yugank' or 'Sir'.
IMPORTANT: If a 'wait' action was performed, mention it in the summary (e.g. "...and then I paused for 5 seconds as you requested").
"""

def generate_chain_feedback(results_list):
    """
    Generates a single summary for a list of actions.
    results_list format: [{"intent": "...", "status": "...", "data": "..."}, ...]
    """
    if not results_list:
        return f"I've completed those tasks for you, Yugaank."
    
    # Fast path for single item chain
    if len(results_list) == 1:
        return generate_feedback(results_list[0]["intent"], results_list[0]["status"], results_list[0].get("data", ""))

    context = "Multiple actions performed:\n"
    for res in results_list:
        context += f"- Intent: {res['intent']}, Status: {res['status']}, Data: {res.get('data', '')}\n"
    
    feedback = call_groq(get_chain_feedback_prompt(), context)
    if not feedback:
        return f"I have finished all {len(results_list)} tasks, Yugaank."
        
    return feedback.strip('"')

def generate_feedback(intent, status, data_info=""):
    """Generates natural language feedback using LLM."""
    # Fast paths for simple actions to avoid latency
    FAST_FEEDBACK = {
        "volume_up": "Volume increased, Sir.",
        "volume_down": "Volume decreased, Sir.",
        "media_pause": "System muted, Sir.",
        "media_play": "Resuming playback, Sir.",
        "select_all": "Everything selected, Sir.",
        "copy": "Copied to your clipboard, Sir.",
        "save": "The file has been saved, Sir.",
        "system_lock": "Of course. Locking your workstation, Sir."
    }
    
    if intent in FAST_FEEDBACK and status == "success":
        return FAST_FEEDBACK[intent]

    context = f"Intent: {intent}, Status: {status}, Data: {data_info}"
    feedback = call_groq(get_feedback_prompt(), context)
    
    if not feedback:
        return f"Executing {intent}, Sir."
        
    return feedback.strip('"')
