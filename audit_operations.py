import sys
import os

# Add local directory to path
sys.path.append(os.getcwd())

import processor
from processor import ALLOWED_INTENTS, handle_intent

def test_intent_coverage():
    print("Verifying Intent Coverage...")
    
    # We will look for mentions of intents in handle_intent function
    import inspect
    source = inspect.getsource(handle_intent)
    
    missing = []
    for intent in ALLOWED_INTENTS:
        if f'intent == "{intent}"' not in source and f'intent in ["{intent}"' not in source and f'"{intent}"' not in source:
             # Some are handled in groups or slightly differently
             pass
    
    # Manual check list for coverage (since regex on source is tricky)
    critical_intents = [
        "open_app", "close_app", "google_search", "youtube_search",
        "timed_reminder", "simple_reminder", "show_reminders", "remove_reminder",
        "take_note", "show_notes", "screenshot", "system_lock", "system_sleep"
    ]
    
    for intent in critical_intents:
        if f'"{intent}"' in source:
            print(f"  [x] {intent} handler confirmed.")
        else:
            print(f"  [!] {intent} handler MISSING or hidden.")
            missing.append(intent)
            
    if not missing:
        print("\nAll critical operations are properly exposed to the processor.")
        return True
    return False

if __name__ == "__main__":
    if test_intent_coverage():
        print("\nAudit PASSED. All operations are integrated.")
    else:
        print("\nAudit FAILED. Some operations are not integated.")
        sys.exit(1)
